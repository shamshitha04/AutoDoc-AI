# Step 2 Implementation Instructions - Parsing Logic (Foundation)

## Goal
Implement a robust parser that converts Python (and later JS/TS) source code into a clean, normalized list of route dictionaries. This is the authoritative source of truth for endpoints.

## Scope (Step 2 Only)
- Implement Python parsing via AST.
- Define normalized output schema for routes.
- Add fixtures and unit tests for FastAPI and Flask examples.
- JS/TS parsing can be stubbed with TODOs but not fully implemented in this step.

## Output Schema (Route Dictionary)
Define a consistent schema returned by `parse_files`:
```
{
  "file_path": str,
  "framework": "fastapi" | "flask" | "unknown",
  "http_method": "GET" | "POST" | "PUT" | "PATCH" | "DELETE" | "OPTIONS" | "HEAD" | "UNKNOWN",
  "path": str,
  "handler_name": str,
  "signature": {
    "parameters": [
      {"name": str, "type": str | null, "default": str | null}
    ],
    "return_type": str | null
  },
  "docstring": str | null,
  "decorators": [str],
  "framework_traits": [str],
  "inferred_status_codes": [int],
  "source_snippet": str
}
```

Notes:
- `framework_traits` should capture FastAPI `Depends`, `Request`, `Form`, and Flask `request.args`, `request.form` usage if found.
- `source_snippet` should include the function definition and its docstring block only (keep short and deterministic).

## Parser Architecture
### Files and Functions
- In `parser.py`, implement:
  - `def parse_files(files: list[tuple[str, bytes]]) -> list[dict]:`
  - `def parse_python_file(file_path: str, source: str) -> list[dict]:`
  - `def extract_routes_from_ast(tree: ast.AST, file_path: str, source_lines: list[str]) -> list[dict]:`

### Framework Detection
- FastAPI routes: detect decorators such as `@app.get`, `@app.post`, `@router.get`, etc.
- Flask routes: detect `@app.route` decorator with methods list.
- If no known decorators, skip the function.

### HTTP Method and Path Extraction
- FastAPI: parse decorator attribute (`get`, `post`) and first arg (path).
- Flask: parse `@app.route("/path", methods=["GET", "POST"])`.
- If methods are missing in Flask, default to `GET`.

### Type Hint Mapping (Partial)
- Convert Python type hints to OpenAPI-like strings:
  - `int` -> `integer`
  - `float` -> `number`
  - `str` -> `string`
  - `bool` -> `boolean`
  - `List[T]` -> `array[T]`
- If unknown, keep original type string.
- Return type should be captured if annotated.

### Logic Trace for Status Codes (Minimal)
- Scan function body for:
  - `raise HTTPException(status_code=...)`
  - `abort(404)` in Flask
  - `return` with tuples like `(data, 201)` or `return data, 201`
- Collect unique status codes as `inferred_status_codes`.

### Docstring and Signature
- Use `ast.get_docstring(node)` for docstrings.
- For parameters, capture name, type annotation string, and default value string if present.

## Unit Tests
Create test inputs and expected outputs in `tests/`:
- `tests/fixtures/fastapi_example.py`
- `tests/fixtures/flask_example.py`
- `tests/test_parser.py`

Test coverage:
- FastAPI GET and POST routes with type hints and docstrings.
- Flask route with methods list and default GET.
- Status code inference from `HTTPException`, `abort`, and tuple returns.

## Error Handling
- Gracefully skip files that fail to parse and log a clear error string (do not crash).
- If AST parsing fails, return empty list for that file.

## Done Criteria
- `parse_files` returns a non-empty list for the fixtures.
- All tests pass for the defined cases.
- Output schema matches the structure above.

## Non-Goals in Step 2
- No vector DB integration.
- No LLM prompt creation.
- No Streamlit wiring beyond existing placeholders.
