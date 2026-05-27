# Step 1 Implementation Instructions - Scaffolding and Configuration

## Goal
Set up the project structure, baseline Streamlit app, and dependency list to support file uploads and future pipeline steps.

## Scope (Step 1 Only)
- Create folders and empty modules for future steps.
- Add `requirements.txt` with initial dependencies.
- Implement a minimal Streamlit UI shell with upload, progress placeholders, and tabs.
- Do not implement parsing, vector store, or LLM generation logic yet.

## Directory Structure
Create the following structure at the workspace root:
```
/app.py
/parser.py
/vector_store.py
/generator.py
/prompts/
/utils/
/tests/
```

Notes:
- Leave `parser.py`, `vector_store.py`, and `generator.py` as stubs with minimal placeholder functions.
- `prompts/` will hold prompt templates later.
- `utils/` will hold shared helpers later.
- `tests/` will hold unit tests later.

## Requirements
Create `requirements.txt` with the following baseline packages:
- `streamlit`
- `chromadb`
- `langchain`
- `ollama`
- `tree-sitter`
- `tree-sitter-languages`
- `pydantic`
- `python-dotenv`

Notes:
- Keep versions unpinned for now unless a conflict is discovered.
- `tree-sitter-languages` simplifies grammar setup for JS/TS.

## Virtual Environment
Create and activate a local virtual environment before installing dependencies.

Windows (PowerShell):
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Then install dependencies:
```
pip install -r requirements.txt
```

Notes:
- Add `.venv/` to `.gitignore` when the repo is initialized.
- If activation is blocked, set `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`.

## app.py (Streamlit skeleton)
Implement a minimal UI that supports:
- App title and short description.
- File uploader for `.py`, `.js`, `.ts`, and `.zip`.
- A placeholder progress area showing stages: Parsing, Indexing, Generating.
- Tabs for Markdown, Swagger/JSON, and Integration outputs.
- A disabled "Generate" button placeholder until backend wiring exists.
- A "Clear Cache" button placeholder.

Suggested layout:
1. `st.title` and `st.caption`
2. File uploader with `accept_multiple_files=True`
3. Progress section using `st.status` or `st.progress` with text labels
4. Tabs via `st.tabs(["Markdown", "Swagger/JSON", "Integration"])`
5. Placeholder content in each tab: `st.info("Output will appear here.")`

## parser.py
Add a placeholder function signature that will be implemented in Step 2:
- `def parse_files(files: list[tuple[str, bytes]]) -> list[dict]:`
- Return an empty list for now.

## vector_store.py
Add placeholders for Step 3:
- `def build_vector_index(chunks: list[dict]) -> object:`
- `def query_related_context(query: str) -> list[dict]:`
- Return `None` or empty list for now.

## generator.py
Add placeholders for Step 4:
- `def generate_docs(routes: list[dict], context: list[dict]) -> dict:`
- Return an empty dict for now.

## Minimal Validation
- Run Streamlit locally to confirm the UI loads and file upload works.
- Ensure the app runs without import errors.

## Done Criteria
- Files and folders exist as defined above.
- `requirements.txt` exists with the listed dependencies.
- Streamlit UI launches and displays uploader, progress placeholders, and tabs.
- No parsing or LLM logic is implemented yet.
