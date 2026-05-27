from __future__ import annotations

import json
import logging
import os
from typing import List, Dict, Any, Tuple

from langchain_core.prompts import ChatPromptTemplate


from utils.logger import get_logger, log_event

logger = get_logger(__name__)

SYSTEM_PERSONA = (
    "You are a Senior Technical Writer. For web endpoints, strictly follow OpenAPI 3.0. "
    "For internal functions, write clear, standard code documentation."
)

GUARDRAILS = (
    "Only document endpoints present in Route Data. "
    "If context conflicts, prefer Route Data. "
    "Do not invent models; if unknown, mark as unknown or omit."
)


def generate_docs(routes: List[Dict[str, Any]], context: List[Dict[str, Any]]) -> Dict[str, Any]:
    import concurrent.futures

    markdown_sections: List[str] = []
    openapi_root = {"openapi": "3.0.0", "info": {"title": "AutoDoc AI", "version": "1.0"}, "paths": {}}
    errors: List[str] = []

    def process_route(route: Dict[str, Any]) -> Tuple[str, str | None, str | None]:
        md_prompt = build_markdown_prompt(route, context)
        md_out = _call_llm(md_prompt)
        
        is_generic = route.get("framework") == "generic"
        
        # The user requested that JSON always populates, even for generic internal functions.
        oa_prompt = build_openapi_prompt(route, context)
        oa_out = _call_llm(oa_prompt)
            
        return md_out, oa_out, None

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_route = {executor.submit(process_route, route): route for route in routes}
        
        for future in concurrent.futures.as_completed(future_to_route):
            try:
                md_out, oa_out, err = future.result()
                markdown_sections.append(md_out)
                
                if oa_out:
                    is_valid, error = validate_openapi_json(oa_out)
                    if not is_valid:
                        errors.append(error or "OpenAPI JSON validation failed.")
                    else:
                        try:
                            clean_json = _extract_json_from_markdown(oa_out)
                            openapi_doc = json.loads(clean_json)
                            openapi_root["paths"].update(openapi_doc.get("paths", {}))
                        except json.JSONDecodeError as exc:
                            errors.append(f"OpenAPI JSON decode failed: {exc}")
                            
            except Exception as exc:
                errors.append(f"Route generation failed: {exc}")

    log_event(logger, "generation.completed", route_count=len(routes), error_count=len(errors))
    return {
        "markdown": "\n\n".join(markdown_sections).strip(),
        "openapi_json": json.dumps(openapi_root, indent=2),
        "errors": errors,
    }


def build_markdown_prompt(route: Dict[str, Any], context: List[Dict[str, Any]]) -> str:
    route_json = json.dumps(route, indent=2)
    context_json = json.dumps(context, indent=2)
    
    is_generic = route.get("framework") == "generic"
    if is_generic:
        constraints = (
            "- Document the function's purpose, logic, parameters, and return values.\n"
            "- Do not format as an API endpoint (no HTTP headers, curl, etc.).\n"
            "- Treat this as standard backend codebase documentation."
        )
    else:
        constraints = (
            "- Must include: Header, Parameters Table, Body Schema, Curl snippet, Axios snippet.\n"
            "- Must not create endpoints not in Route Data.\n"
        )

    return (
        f"{SYSTEM_PERSONA}\n\n"
        "Source Data (authoritative):\n"
        f"{route_json}\n\n"
        "Related Context:\n"
        f"{context_json}\n\n"
        "Output Constraints:\n"
        f"{constraints}\n"
        f"- {GUARDRAILS}\n\n"
        "Produce GitHub-Flavored Markdown only."
    )


def build_openapi_prompt(route: Dict[str, Any], context: List[Dict[str, Any]]) -> str:
    route_json = json.dumps(route, indent=2)
    context_json = json.dumps(context, indent=2)
    
    is_generic = route.get("framework") == "generic"
    if is_generic:
        constraints = (
            "- This is an internal function, but you MUST format it as a valid OpenAPI 3.0 path.\n"
            "- Invent a reasonable HTTP method (e.g., POST) and path (e.g., /api/internal/{handler_name}).\n"
            "- Include parameters in the request body or query as appropriate.\n"
            "- Must emit valid JSON for OpenAPI 3.0."
        )
    else:
        constraints = (
            "- Must emit valid JSON for OpenAPI 3.0.\n"
            "- Must only include the endpoint from Route Data.\n"
            f"- {GUARDRAILS}\n"
        )

    return (
        f"You are a Senior Technical Writer.\n\n"
        "Source Data:\n"
        f"{route_json}\n\n"
        "Related Context:\n"
        f"{context_json}\n\n"
        "Output Constraints:\n"
        f"{constraints}\n\n"
        "Return a JSON object with keys: openapi, info, paths."
    )


def _extract_json_from_markdown(text: str) -> str:
    import re
    match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    match = re.search(r"```\s*(.*?)\s*```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()

def validate_openapi_json(json_text: str) -> Tuple[bool, str | None]:
    json_text = _extract_json_from_markdown(json_text)
    try:
        data = json.loads(json_text)
    except json.JSONDecodeError as exc:
        return False, f"OpenAPI JSON invalid: {exc}"

    for key in ("openapi", "info", "paths"):
        if key not in data:
            return False, f"OpenAPI JSON missing key: {key}"

    return True, None


def _call_llm(prompt: str) -> str:
    import requests
    api_key = os.getenv("GROK_API_KEY")
    api_base = os.getenv("GROK_API_BASE", "https://api.groq.com/openai/v1")
    model = os.getenv("GROK_MODEL", "llama-3.1-8b-instant")
    
    if not api_key:
        raise ValueError("GROK_API_KEY environment variable is not set. Cannot use Groq models.")
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PERSONA},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2
    }
    try:
        resp = requests.post(f"{api_base}/chat/completions", headers=headers, json=payload)
        if resp.status_code != 200:
            raise RuntimeError(f"Groq API Error {resp.status_code}: {resp.text}")
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        log_event(logger, "llm.call_failed", error=str(exc))
        raise RuntimeError(f"Groq LLM call failed: {exc}") from exc

