from __future__ import annotations

import ast
import logging
from typing import List, Tuple, Dict, Any

from utils.logger import get_logger, log_event

logger = get_logger(__name__)

FASTAPI_METHODS = {"get", "post", "put", "patch", "delete", "options", "head", "api_route"}


def parse_files(files: List[Tuple[str, bytes]]) -> List[Dict[str, Any]]:
    routes: List[Dict[str, Any]] = []
    for file_path, content in files:
        if not file_path.endswith(".py"):
            # TODO: JS/TS parsing via Tree-sitter (Step 2 scope excludes full implementation)
            continue
        try:
            source = content.decode("utf-8")
        except UnicodeDecodeError:
            source = content.decode("utf-8", errors="replace")
        routes.extend(parse_python_file(file_path, source))
    log_event(logger, "parse_files.completed", file_count=len(files), route_count=len(routes))
    return routes


def parse_python_file(file_path: str, source: str) -> List[Dict[str, Any]]:
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        log_event(logger, "parse_python_file.failed", file_path=file_path, error=str(exc))
        return []

    source_lines = source.splitlines()
    routes = extract_routes_from_ast(tree, file_path, source, source_lines)
    log_event(logger, "parse_python_file.completed", file_path=file_path, route_count=len(routes))
    return routes


def extract_routes_from_ast(
    tree: ast.AST, file_path: str, source: str, source_lines: List[str]
) -> List[Dict[str, Any]]:
    routes: List[Dict[str, Any]] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        found_route = False
        for decorator in node.decorator_list:
            route_data = _parse_decorator(decorator, node, file_path, source, source_lines)
            if route_data:
                routes.extend(route_data)
                found_route = True
                break
                
        if not found_route:
            routes.append(
                _build_route_dict(
                    file_path=file_path,
                    framework="generic",
                    http_method="GET",
                    path=f"/{node.name}",
                    node=node,
                    source=source,
                    source_lines=source_lines,
                )
            )

    return routes


def _parse_decorator(
    decorator: ast.AST,
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    file_path: str,
    source: str,
    source_lines: List[str],
) -> List[Dict[str, Any]] | None:
    # Handle Attribute decorators (e.g., @app.get, @router.post)
    if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute):
        attr = decorator.func.attr
        if attr in FASTAPI_METHODS:
            path = _get_string_arg(decorator.args)
            if path is None:
                log_event(logger, "parse_decorator.missing_path", attr=attr, node=node.name)
                return None
            
            methods = [attr.upper()]
            if attr == "api_route":
                methods = _get_methods_kwarg(decorator) or ["GET"]
                
            return [
                _build_route_dict(
                    file_path=file_path,
                    framework="fastapi",
                    http_method=method,
                    path=path,
                    node=node,
                    source=source,
                    source_lines=source_lines,
                )
                for method in methods
            ]
            
        if attr == "route":
            path = _get_string_arg(decorator.args)
            if path is None:
                log_event(logger, "parse_decorator.missing_path", attr=attr, node=node.name)
                return None
            methods = _get_methods_kwarg(decorator) or ["GET"]
            return [
                _build_route_dict(
                    file_path=file_path,
                    framework="flask",
                    http_method=method,
                    path=path,
                    node=node,
                    source=source,
                    source_lines=source_lines,
                )
                for method in methods
            ]

    # Handle Name decorators (e.g., @get, @route)
    if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Name):
        name = decorator.func.id
        if name in FASTAPI_METHODS or name == "route":
            path = _get_string_arg(decorator.args)
            if path is None:
                return None
            
            framework = "fastapi" if name != "route" else "flask"
            methods = [name.upper()] if name != "route" and name != "api_route" else (_get_methods_kwarg(decorator) or ["GET"])
            
            return [
                _build_route_dict(
                    file_path=file_path,
                    framework=framework,
                    http_method=method,
                    path=path,
                    node=node,
                    source=source,
                    source_lines=source_lines,
                )
                for method in methods
            ]

    return None


def _build_route_dict(
    *,
    file_path: str,
    framework: str,
    http_method: str,
    path: str,
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    source: str,
    source_lines: List[str],
) -> Dict[str, Any]:
    docstring = ast.get_docstring(node)
    decorators = [
        _get_source_segment(source, decorator) or ast.dump(decorator)
        for decorator in node.decorator_list
    ]

    signature = _build_signature(node, source)
    inferred_status_codes = _infer_status_codes(node)
    framework_traits = _extract_framework_traits(node)
    source_snippet = _build_source_snippet(node, source_lines)

    return {
        "file_path": file_path,
        "framework": framework,
        "http_method": http_method,
        "path": path,
        "handler_name": node.name,
        "signature": signature,
        "docstring": docstring,
        "decorators": decorators,
        "framework_traits": sorted(framework_traits),
        "inferred_status_codes": sorted(inferred_status_codes),
        "source_snippet": source_snippet,
    }


def _build_signature(node: ast.FunctionDef | ast.AsyncFunctionDef, source: str) -> Dict[str, Any]:
    parameters: List[Dict[str, Any]] = []

    positional = list(node.args.args)
    kwonly = list(node.args.kwonlyargs)
    all_args = positional + kwonly

    defaults: List[ast.expr | None] = [None] * (len(all_args) - len(node.args.defaults))
    defaults.extend(node.args.defaults)
    kw_defaults = node.args.kw_defaults or []
    defaults = defaults[: len(positional)] + kw_defaults

    for arg, default in zip(all_args, defaults, strict=False):
        parameters.append(
            {
                "name": arg.arg,
                "type": _format_annotation(arg.annotation, source),
                "default": _format_default(default, source),
            }
        )

    if node.args.vararg:
        parameters.append(
            {
                "name": f"*{node.args.vararg.arg}",
                "type": _format_annotation(node.args.vararg.annotation, source),
                "default": None,
            }
        )
    if node.args.kwarg:
        parameters.append(
            {
                "name": f"**{node.args.kwarg.arg}",
                "type": _format_annotation(node.args.kwarg.annotation, source),
                "default": None,
            }
        )

    return {
        "parameters": parameters,
        "return_type": _format_annotation(node.returns, source),
    }


def _infer_status_codes(node: ast.FunctionDef | ast.AsyncFunctionDef) -> List[int]:
    codes: set[int] = set()

    for child in ast.walk(node):
        if isinstance(child, ast.Raise):
            exc = child.exc
            if isinstance(exc, ast.Call):
                if _is_name_or_attr(exc.func, "HTTPException"):
                    code = _get_keyword_int(exc, "status_code")
                    if code is not None:
                        codes.add(code)
        if isinstance(child, ast.Call) and _is_name_or_attr(child.func, "abort"):
            code = _get_int_arg(child.args)
            if code is not None:
                codes.add(code)
        if isinstance(child, ast.Return):
            code = _extract_status_from_return(child)
            if code is not None:
                codes.add(code)

    return list(codes)


def _extract_status_from_return(node: ast.Return) -> int | None:
    if isinstance(node.value, ast.Tuple) and len(node.value.elts) >= 2:
        code_node = node.value.elts[1]
        if isinstance(code_node, ast.Constant) and isinstance(code_node.value, int):
            return code_node.value
    return None


def _extract_framework_traits(node: ast.FunctionDef | ast.AsyncFunctionDef) -> set[str]:
    traits: set[str] = set()
    for arg in node.args.args + node.args.kwonlyargs:
        trait = _annotation_name(arg.annotation)
        if trait in {"Depends", "Request", "Form"}:
            traits.add(trait)

    for child in ast.walk(node):
        if isinstance(child, ast.Call) and _is_name_or_attr(child.func, "Depends"):
            traits.add("Depends")
        if isinstance(child, ast.Call) and _is_name_or_attr(child.func, "Form"):
            traits.add("Form")
        if isinstance(child, ast.Attribute) and isinstance(child.value, ast.Name):
            if child.value.id == "request" and child.attr in {"args", "form"}:
                traits.add(f"request.{child.attr}")

    return traits


def _build_source_snippet(
    node: ast.FunctionDef | ast.AsyncFunctionDef, source_lines: List[str]
) -> str:
    start = max(node.lineno - 1, 0)
    end = node.lineno
    if node.body and isinstance(node.body[0], ast.Expr):
        if isinstance(node.body[0].value, ast.Constant) and isinstance(
            node.body[0].value.value, str
        ):
            if node.body[0].end_lineno is not None:
                end = node.body[0].end_lineno
    snippet_lines = source_lines[start:end]
    return "\n".join(snippet_lines).strip()


def _get_string_arg(args: List[ast.expr]) -> str | None:
    if not args:
        return None
    first = args[0]
    if isinstance(first, ast.Constant) and isinstance(first.value, str):
        return first.value
    return None


def _get_methods_kwarg(call: ast.Call) -> List[str]:
    for keyword in call.keywords:
        if keyword.arg == "methods":
            return _extract_string_list(keyword.value)
    return []


def _extract_string_list(node: ast.expr) -> List[str]:
    values: List[str] = []
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        for elt in node.elts:
            if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                values.append(elt.value.upper())
    elif isinstance(node, ast.Constant) and isinstance(node.value, str):
        values.append(node.value.upper())
    return values


def _get_source_segment(source: str, node: ast.AST) -> str | None:
    try:
        return ast.get_source_segment(source, node)
    except Exception:
        return None


def _format_annotation(annotation: ast.expr | None, source: str) -> str | None:
    if annotation is None:
        return None

    if isinstance(annotation, ast.Name):
        return _map_type_name(annotation.id)
    if isinstance(annotation, ast.Attribute):
        return annotation.attr
    if isinstance(annotation, ast.Subscript):
        base = _format_annotation(annotation.value, source)
        inner = _format_annotation(_get_subscript_value(annotation), source)
        if base and inner:
            return f"{base}[{inner}]"
        return _get_source_segment(source, annotation)
    if isinstance(annotation, ast.BinOp) and isinstance(annotation.op, ast.BitOr):
        left = _format_annotation(annotation.left, source)
        right = _format_annotation(annotation.right, source)
        if left and right:
            return f"{left} | {right}"
    return _get_source_segment(source, annotation) or ast.dump(annotation)


def _annotation_name(annotation: ast.expr | None) -> str | None:
    if isinstance(annotation, ast.Name):
        return annotation.id
    if isinstance(annotation, ast.Attribute):
        return annotation.attr
    if isinstance(annotation, ast.Subscript):
        return _annotation_name(annotation.value)
    return None


def _map_type_name(name: str) -> str:
    mapping = {
        "int": "integer",
        "float": "number",
        "str": "string",
        "bool": "boolean",
        "List": "array",
        "list": "array",
    }
    return mapping.get(name, name)


def _format_default(default: ast.expr | None, source: str) -> str | None:
    if default is None:
        return None
    if isinstance(default, ast.Constant):
        return repr(default.value)
    return _get_source_segment(source, default)


def _get_subscript_value(node: ast.Subscript) -> ast.expr | None:
    return node.slice if not isinstance(node.slice, ast.Index) else node.slice.value


def _get_keyword_int(call: ast.Call, keyword_name: str) -> int | None:
    for keyword in call.keywords:
        if keyword.arg == keyword_name:
            if isinstance(keyword.value, ast.Constant) and isinstance(keyword.value.value, int):
                return keyword.value.value
    return None


def _get_int_arg(args: List[ast.expr]) -> int | None:
    if not args:
        return None
    first = args[0]
    if isinstance(first, ast.Constant) and isinstance(first.value, int):
        return first.value
    return None


def _is_name_or_attr(node: ast.AST, name: str) -> bool:
    if isinstance(node, ast.Name):
        return node.id == name
    if isinstance(node, ast.Attribute):
        return node.attr == name
    return False
