import json

import generator
import vector_store
from parser import parse_files


def test_parser_generator_smoke(monkeypatch):
    def fake_llm(prompt: str) -> str:
        if "Return a JSON object" in prompt:
            return json.dumps({"openapi": "3.0.0", "info": {"title": "Test", "version": "1"}, "paths": {"/items": {"get": {}}}})
        return "# Doc\n\nSample output."

    monkeypatch.setattr(generator, "_call_llm", fake_llm)

    source = b"""
from fastapi import FastAPI
app = FastAPI()

@app.get('/items')
def list_items():
    return []
"""
    routes = parse_files([("sample.py", source)])
    chunks = vector_store.build_chunks_from_routes(routes)

    monkeypatch.setattr(vector_store, "_embed_texts", lambda texts: [[0.1, 0.2, 0.3] for _ in texts])
    collection = vector_store.build_vector_index(chunks)
    context = vector_store.query_related_context(collection, "list items", k=1)

    output = generator.generate_docs(routes, context)
    assert "Sample output" in output["markdown"]
    openapi = json.loads(output["openapi_json"])
    assert "/items" in openapi.get("paths", {})
