# Step 3 Implementation Instructions - Vector Store Setup (ChromaDB + Embeddings)

## Goal
Implement the vector database integration that ingests parsed route data and related code context, generates embeddings locally via Ollama, and enables semantic retrieval for related models.

## Scope (Step 3 Only)
- Implement chunking of parsed routes into embedding-ready documents.
- Connect to ChromaDB, create/reset collection per session.
- Use Ollama embeddings for vectorization.
- Provide a retrieval function that returns related context for a given route.
- No LLM prompt generation or UI wiring beyond existing placeholders.

## Data Flow
1. Parsed routes from Step 2 -> chunking -> embedding docs.
2. Store docs + embeddings in ChromaDB (fresh per session).
3. Retrieve relevant docs by semantic query for each route.

## Vector Store Schema
Each stored document should include:
```
{
  "id": str,
  "text": str,
  "metadata": {
    "file_path": str,
    "symbol": str,
    "kind": "route" | "model" | "comment",
    "framework": str,
    "path": str | null,
    "http_method": str | null
  }
}
```

## Chunking Strategy
- For each route dict:
  - Create a chunk with route metadata + docstring + source_snippet.
  - Include the nearest preceding comments if present (from parser output if available).
- For model definitions (Pydantic, SQLAlchemy), add chunks as separate `kind: "model"`.
  - If model extraction is not available yet, leave TODOs but keep interfaces ready.

## Embeddings
- Use a local Ollama embedding model (e.g., `nomic-embed-text`).
- Provide a single helper that maps list[str] -> list[list[float]].
- The embedding model name should be configurable (env var with fallback default).

## ChromaDB Setup
- Use a per-session collection name such as `autodoc_session_{timestamp}`.
- Always clear/refresh on each new upload to satisfy PRD requirements.
- Persist in-memory only unless a local path is explicitly configured.

## Required Functions (vector_store.py)
Implement the following:
- `def build_vector_index(chunks: list[dict]) -> object:`
  - Initializes ChromaDB client and collection.
  - Embeds all `text` fields and upserts them with metadata.
  - Returns the collection handle.

- `def query_related_context(collection: object, query: str, k: int = 5) -> list[dict]:`
  - Embeds the query.
  - Returns top-k documents with metadata and distance.

- `def reset_collection() -> None:`
  - Clears existing collection and releases memory.

## Configuration
Add environment config keys (via `.env` later):
- `OLLAMA_EMBED_MODEL` (default: `nomic-embed-text`)
- `CHROMA_COLLECTION_PREFIX` (default: `autodoc_session`)
- `CHROMA_PERSIST_PATH` (optional, default: in-memory)

## Error Handling
- If embedding call fails, return a clear error and stop ingestion.
- If ChromaDB is unavailable, surface a descriptive exception.
- Fail closed: do not proceed with empty embeddings.

## Tests
Add unit tests or lightweight integration tests:
- Verify `build_vector_index` creates collection and inserts docs.
- Verify `query_related_context` returns expected metadata shape.
- Use small deterministic dummy chunks to keep tests stable.

## Done Criteria
- A list of parsed routes can be transformed into stored documents.
- Vector store initializes cleanly per session.
- Semantic retrieval returns related context for a route query.

## Non-Goals in Step 3
- No LLM prompt engineering.
- No Streamlit wiring beyond placeholder calls.
- No complex model extraction beyond route chunks (leave TODOs).
