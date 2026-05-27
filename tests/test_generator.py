import json

import generator


def test_prompt_builders_include_sections():
    route = {"handler_name": "get_user", "path": "/users/{id}", "http_method": "GET"}
    context = [{"id": "doc-1", "text": "Model: User"}]

    markdown_prompt = generator.build_markdown_prompt(route, context)
    openapi_prompt = generator.build_openapi_prompt(route, context)

    assert "Route Data" in markdown_prompt
    assert "Related Context" in markdown_prompt
    assert "Output Constraints" in markdown_prompt
    assert "GitHub-Flavored Markdown" in markdown_prompt
    assert "Only document endpoints present in Route Data" in markdown_prompt
    assert "get_user" in markdown_prompt
    assert "/users/{id}" in markdown_prompt

    assert "Route Data" in openapi_prompt
    assert "Related Context" in openapi_prompt
    assert "Output Constraints" in openapi_prompt
    assert "OpenAPI" in openapi_prompt
    assert "Only document endpoints present in Route Data" in openapi_prompt


def test_validate_openapi_json():
    valid = json.dumps({"openapi": "3.0.0", "info": {"title": "Test", "version": "1"}, "paths": {}})
    is_valid, error = generator.validate_openapi_json(valid)
    assert is_valid
    assert error is None

    invalid = "{not json}"
    is_valid, error = generator.validate_openapi_json(invalid)
    assert not is_valid
    assert error

    missing = json.dumps({"openapi": "3.0.0", "info": {"title": "Test", "version": "1"}})
    is_valid, error = generator.validate_openapi_json(missing)
    assert not is_valid
    assert "paths" in error


def test_generate_docs_uses_llm(monkeypatch):
    def fake_llm(prompt: str) -> str:
        if "Return a JSON object" in prompt:
            return json.dumps({"openapi": "3.0.0", "info": {"title": "Test", "version": "1"}, "paths": {"/users": {"get": {}}}})
        return "# Doc\n\nSample output."

    monkeypatch.setattr(generator, "_call_llm", fake_llm)

    routes = [{"handler_name": "get_user", "path": "/users", "http_method": "GET"}]
    context = []
    output = generator.generate_docs(routes, context)

    assert "markdown" in output
    assert "openapi_json" in output
    assert "errors" in output
    assert "Sample output" in output["markdown"]
    assert "paths" in json.loads(output["openapi_json"])


def test_generate_docs_collects_errors(monkeypatch):
    def fake_llm(prompt: str) -> str:
        if "OpenAPI" in prompt:
            return "{bad json"
        return "# Doc\n\nSample output."

    monkeypatch.setattr(generator, "_call_llm", fake_llm)

    routes = [
        {"handler_name": "get_user", "path": "/users", "http_method": "GET"},
        {"handler_name": "create_user", "path": "/users", "http_method": "POST"},
    ]
    output = generator.generate_docs(routes, [])

    assert output["errors"]
    assert output["markdown"]


def test_generate_docs_empty_routes(monkeypatch):
    monkeypatch.setattr(generator, "_call_llm", lambda _: "")
    output = generator.generate_docs([], [])
    assert output["markdown"] == ""
    assert "paths" in json.loads(output["openapi_json"])
