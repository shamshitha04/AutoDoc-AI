from __future__ import annotations

import logging
import os
import time
import uuid
from typing import List, Dict, Any

import chromadb

from utils.logger import get_logger, log_event

logger = get_logger(__name__)

_client: chromadb.Client | None = None
_collection = None
_collection_name: str | None = None


def build_vector_index(chunks: List[Dict[str, Any]]) -> object:
    if not chunks:
        raise ValueError("No chunks provided for vector indexing.")

    client = _get_client()
    collection = _create_collection(client)

    texts = [chunk["text"] for chunk in chunks]
    ids = [chunk["id"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]

    collection.upsert(ids=ids, documents=texts, metadatas=metadatas)
    log_event(logger, "vector_index.upserted", chunk_count=len(chunks))
    return collection


def query_related_context(collection: object, query: str, k: int = 5) -> List[Dict[str, Any]]:
    if collection is None:
        raise ValueError("Collection is not initialized.")

    results = collection.query(query_texts=[query], n_results=k)

    output: List[Dict[str, Any]] = []

    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for idx, doc_id in enumerate(ids):
        output.append(
            {
                "id": doc_id,
                "text": documents[idx] if idx < len(documents) else None,
                "metadata": metadatas[idx] if idx < len(metadatas) else None,
                "distance": distances[idx] if idx < len(distances) else None,
            }
        )

    log_event(logger, "vector_index.queried", query=query, result_count=len(output))
    return output


def reset_collection() -> None:
    global _collection, _collection_name
    client = _get_client()
    if _collection_name:
        try:
            client.delete_collection(_collection_name)
        except Exception as exc:
            log_event(logger, "vector_index.delete_failed", collection=_collection_name, error=str(exc))
    log_event(logger, "vector_index.reset")
    _collection = None
    _collection_name = None


def build_chunks_from_routes(routes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    chunks: List[Dict[str, Any]] = []
    for route in routes:
        text = _build_route_text(route)
        chunks.append(
            {
                "id": route.get("handler_name") or str(uuid.uuid4()),
                "text": text,
                "metadata": {
                    "file_path": route.get("file_path"),
                    "symbol": route.get("handler_name"),
                    "kind": "route",
                    "framework": route.get("framework"),
                    "path": route.get("path"),
                    "http_method": route.get("http_method"),
                },
            }
        )

    # TODO: add model chunks for Pydantic/SQLAlchemy when extraction is implemented
    return chunks


def _build_route_text(route: Dict[str, Any]) -> str:
    parts = [
        f"Handler: {route.get('handler_name')}",
        f"Method: {route.get('http_method')}",
        f"Path: {route.get('path')}",
    ]
    docstring = route.get("docstring")
    if docstring:
        parts.append(f"Docstring: {docstring}")
    source_snippet = route.get("source_snippet")
    if source_snippet:
        parts.append("Source:\n" + source_snippet)
    return "\n".join(parts)


def _get_client() -> chromadb.Client:
    global _client
    if _client is not None:
        return _client

    persist_path = os.getenv("CHROMA_PERSIST_PATH")
    if persist_path:
        _client = chromadb.PersistentClient(path=persist_path)
    else:
        _client = chromadb.Client()
    return _client


def _create_collection(client: chromadb.Client) -> object:
    global _collection, _collection_name
    prefix = os.getenv("CHROMA_COLLECTION_PREFIX", "autodoc_session")
    collection_name = f"{prefix}_{int(time.time())}_{uuid.uuid4().hex[:8]}"

    _collection = client.create_collection(name=collection_name)
    _collection_name = collection_name
    log_event(logger, "vector_index.created", collection=collection_name)
    return _collection


