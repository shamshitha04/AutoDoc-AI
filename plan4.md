# Step 4 Implementation Instructions - LLM Prompt Engineering and Generation

## Goal
Implement the generation pipeline that combines parsed route data and retrieved context into GitHub-Flavored Markdown and valid OpenAPI JSON using a local Ollama model and LangChain.

## Scope (Step 4 Only)
- Build prompt templates and invocation logic.
- Integrate with local Ollama model via LangChain.
- Add JSON validation for OpenAPI output.
- No new parsing or vector store logic; consume outputs from Steps 2 and 3.

## Inputs and Outputs
### Inputs
- `routes`: list of route dicts from Step 2.
- `context`: list of retrieved docs from Step 3 (per route).

### Outputs
- A dict with keys:
  - `markdown`: str (GFM documentation)
  - `openapi_json`: str (serialized JSON)
  - `errors`: list[str]

## Prompting Strategy
### System Persona
- "Senior Technical Writer"
- Strictly adheres to OpenAPI 3.0 and does not invent endpoints.

### Prompt Sections
1. **Route Data** (authoritative)
2. **Related Context** (models, comments, related handlers)
3. **Output Constraints**
   - Must include: Header, Parameters Table, Body Schema, Curl snippet, Axios snippet.
   - Must not create endpoints not in `Route Data`.
   - Must emit valid JSON for OpenAPI section.

### Two-Stage Generation (Recommended)
- Stage 1: Generate Markdown documentation only.
- Stage 2: Generate OpenAPI JSON only.
- Benefits: easier validation and fewer formatting conflicts.

## Required Files
Implement in `generator.py`:
- `def generate_docs(routes: list[dict], context: list[dict]) -> dict:`
- `def build_markdown_prompt(route: dict, context: list[dict]) -> str:`
- `def build_openapi_prompt(route: dict, context: list[dict]) -> str:`
- `def validate_openapi_json(json_text: str) -> tuple[bool, str | None]:`

## LangChain Setup
- Use `ChatPromptTemplate` for system + user messages.
- Use `ChatOllama` (or equivalent) with model from env var:
  - `OLLAMA_CHAT_MODEL` (default: `llama3` or `mistral`)
- Set `temperature=0.2` to minimize hallucinations.

## JSON Validation
- Use Python `json.loads` to validate JSON syntax.
- Optionally validate basic OpenAPI fields:
  - `openapi`, `info`, `paths`
- If invalid, return errors in output and fallback to an empty JSON structure.

## Hallucination Guardrails
- Include explicit rules in the prompt:
  - "Only document endpoints present in Route Data."
  - "If context conflicts, prefer Route Data."
  - "Do not invent models; if unknown, mark as `unknown` or omit."

## Generation Flow (Per Route)
1. Retrieve related context from vector store.
2. Build markdown prompt for the route.
3. Generate markdown output.
4. Build OpenAPI prompt for the route.
5. Generate OpenAPI JSON.
6. Validate JSON; collect errors.
7. Append to final aggregated outputs.

## Tests
- Add tests to ensure:
  - Prompt builders include required sections.
  - JSON validator catches invalid JSON.
  - `generate_docs` returns expected keys.
- Mock LLM calls for unit tests (do not call Ollama in tests).

## Done Criteria
- Markdown and JSON outputs are generated for at least one sample route.
- JSON validator rejects invalid OpenAPI and reports errors.
- LLM configuration is controlled by env var and local-only.

## Non-Goals in Step 4
- No Streamlit UI wiring beyond placeholders.
- No vector store or parser changes.
- No attempt to render Markdown in UI.
