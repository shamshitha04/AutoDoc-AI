# AutoDoc AI - Implementation Plan (Draft)

## PRD Review Notes (No Edits Needed)
- Scope is clear and phased; no contradictions found.
- Dependencies are implied but not enumerated (Streamlit, ChromaDB, LangChain, Ollama, Tree-sitter); capture in requirements during scaffolding.
- Multi-file input and ZIP handling are specified; ensure file type validation and safe extraction are in scope.
- Offline requirement suggests explicit network-call guard and user-facing alert; plan includes a check.

## Plan Overview
1. Project scaffolding and environment setup
2. AST/Tree-sitter parsing layer
3. Vector store + embeddings pipeline
4. LLM prompt pipeline + validation
5. Streamlit UI integration and export
6. Hardening: offline guard, cache management, tests

## Detailed Steps
### 1) Scaffolding and configuration
- Create baseline structure: `app.py`, `parser.py`, `vector_store.py`, `generator.py`, `prompts/`, `utils/`, `tests/`.
- Add `requirements.txt` with Streamlit, ChromaDB, LangChain, Ollama client, Tree-sitter (JS/TS), Pydantic.
- Provide a minimal Streamlit skeleton with file upload, placeholders for progress, and tabs.

### 2) Parsing logic (foundation)
- Implement Python AST parser to extract:
  - HTTP method, path, decorator metadata
  - function signature, docstring, type hints
  - return/raise patterns to infer status codes
- Implement JS/TS parsing via Tree-sitter for routes and signatures.
- Normalize output to a list of dictionaries with consistent keys.
- Add unit tests with sample FastAPI and Flask inputs.

### 3) Vector store and embeddings
- Define chunking rules: route handler + preceding comments.
- Build embeddings pipeline using local Ollama embeddings.
- Persist in ChromaDB per session; add refresh and clear controls.
- Add retrieval for related models (Pydantic/SQLAlchemy) based on semantic match.

### 4) Generation pipeline
- Implement prompt templates with persona and OpenAPI-focused output.
- Inject parsed route data and retrieved context.
- Generate Markdown and OpenAPI JSON; run JSON validation pass.
- Add a strict guard to prevent endpoints not present in parsed data.

### 5) Streamlit UI wiring
- Connect upload -> parse -> embed -> generate flow with progress updates.
- Render markdown, JSON, and integration tabs with syntax highlighting.
- Add export buttons for README.md and swagger.json.

### 6) Non-functional requirements
- Offline guard: block external network calls or detect and alert.
- Memory management: Clear Cache button to reset vector DB and model state.
- Logging for errors and validation failures.

## Open Questions
- Target backend frameworks beyond FastAPI and Flask for v1?
- Preferred LLM model names and sizes (Llama 3 / Mistral variants)?
- Embedding model selection (nomic-embed-text vs other local options)?

## Success Criteria
- Parser reliably extracts routes and metadata from sample files.
- Generated Markdown and OpenAPI JSON validate without errors.
- All functionality runs offline with user-visible alerting on network attempts.
