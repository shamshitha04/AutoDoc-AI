from pathlib import Path

from parser import parse_files


FIXTURES_DIR = Path(__file__).parent / "fixtures"


def _load_fixture(name: str) -> tuple[str, bytes]:
    path = FIXTURES_DIR / name
    return str(path), path.read_bytes()


def test_fastapi_routes_parsed():
    files = [_load_fixture("fastapi_example.py")]
    routes = parse_files(files)

    assert routes
    assert len(routes) == 2
    handlers = {route["handler_name"]: route for route in routes}

    get_user = handlers["get_user"]
    assert get_user["framework"] == "fastapi"
    assert get_user["http_method"] == "GET"
    assert get_user["path"] == "/users/{user_id}"
    assert get_user["file_path"].endswith("fastapi_example.py")
    assert "Get user by id." in (get_user["docstring"] or "")
    assert any("app.get" in decorator for decorator in get_user["decorators"])
    assert get_user["source_snippet"]
    assert "Request" in get_user["framework_traits"]
    assert 404 in get_user["inferred_status_codes"]
    assert get_user["signature"]["return_type"] is None
    param_names = [param["name"] for param in get_user["signature"]["parameters"]]
    assert "user_id" in param_names
    user_id = [param for param in get_user["signature"]["parameters"] if param["name"] == "user_id"][0]
    assert user_id["type"] == "integer"

    create_user = handlers["create_user"]
    assert create_user["http_method"] == "POST"
    assert create_user["path"] == "/users"
    assert "Depends" in create_user["framework_traits"]
    assert "Form" in create_user["framework_traits"]
    assert 201 in create_user["inferred_status_codes"]


def test_flask_routes_parsed():
    files = [_load_fixture("flask_example.py")]
    routes = parse_files(files)

    assert routes
    assert len(routes) == 3
    methods = {(route["handler_name"], route["http_method"]) for route in routes}
    assert ("item", "GET") in methods
    assert ("item", "POST") in methods

    ping = [route for route in routes if route["handler_name"] == "ping"]
    assert ping
    assert ping[0]["http_method"] == "GET"
    assert ping[0]["path"] == "/ping"


def test_status_code_inference():
    files = [_load_fixture("flask_example.py")]
    routes = parse_files(files)
    item = [route for route in routes if route["handler_name"] == "item"]
    assert item
    assert "request.args" in item[0]["framework_traits"]
    assert 404 in item[0]["inferred_status_codes"]
    assert 201 in item[0]["inferred_status_codes"]
