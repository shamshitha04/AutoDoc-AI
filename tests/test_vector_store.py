import pytest

import vector_store


def test_build_and_query_vector_index(monkeypatch):
    def fake_embed(texts):
        return [[float(idx), 0.0, 0.0] for idx, _ in enumerate(texts)]

    monkeypatch.setattr(vector_store, "_embed_texts", fake_embed)

    chunks = [
        {
            "id": "route-1",
            "text": "Handler: get_user\nMethod: GET\nPath: /users/{id}",
            "metadata": {
                "file_path": "routes.py",
                "symbol": "get_user",
                "kind": "route",
                "framework": "fastapi",
                "path": "/users/{id}",
                "http_method": "GET",
            },
        },
        {
            "id": "route-2",
            "text": "Handler: create_user\nMethod: POST\nPath: /users",
            "metadata": {
                "file_path": "routes.py",
                "symbol": "create_user",
                "kind": "route",
                "framework": "fastapi",
                "path": "/users",
                "http_method": "POST",
            },
        },
    ]

    collection = vector_store.build_vector_index(chunks)
    results = vector_store.query_related_context(collection, "get user", k=1)

    assert results
    assert results[0]["metadata"]["kind"] == "route"
    assert results[0]["metadata"]["framework"] == "fastapi"
    assert results[0]["metadata"]["file_path"]
    assert results[0]["metadata"]["symbol"]
    assert results[0]["metadata"]["path"]
    assert results[0]["metadata"]["http_method"]


def test_build_chunks_from_routes():
    routes = [
        {
            "file_path": "routes.py",
            "framework": "fastapi",
            "http_method": "GET",
            "path": "/users/{id}",
            "handler_name": "get_user",
            "docstring": "Get user",
            "source_snippet": "def get_user(): ...",
        }
    ]

    chunks = vector_store.build_chunks_from_routes(routes)
    assert len(chunks) == 1
    assert chunks[0]["metadata"]["kind"] == "route"
    assert "Handler: get_user" in chunks[0]["text"]


def test_reset_collection_clears_state(monkeypatch):
    def fake_embed(texts):
        return [[0.1, 0.2, 0.3] for _ in texts]

    monkeypatch.setattr(vector_store, "_embed_texts", fake_embed)

    chunks = [
        {
            "id": "route-1",
            "text": "Handler: get_user\nMethod: GET\nPath: /users/{id}",
            "metadata": {
                "file_path": "routes.py",
                "symbol": "get_user",
                "kind": "route",
                "framework": "fastapi",
                "path": "/users/{id}",
                "http_method": "GET",
            },
        }
    ]

    vector_store.build_vector_index(chunks)
    vector_store.reset_collection()
    assert vector_store._collection_name is None


def test_empty_chunks_raise_error():
    with pytest.raises(ValueError):
        vector_store.build_vector_index([])
