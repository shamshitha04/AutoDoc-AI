# AutoDoc AI

**Privacy-first, local-only API documentation generator.**

AutoDoc AI is a developer tool designed to eliminate "documentation debt." It transforms raw backend source code into interactive, standardized API documentation. By utilizing LLMs and Abstract Syntax Tree (AST) parsing, it ensures your documentation stays accurate and up-to-date with your codebase.

## 🚀 Features

- **Deep Code Parsing**: Uses AST (for Python) and Tree-sitter (for JS/TS) to analyze decorators, function signatures, and docstrings.
- **Contextual Memory (RAG)**: Integrates with ChromaDB as a vector database to fetch related data models and ensure accurate documentation of request/response bodies.
- **Groq LLM Integration**: Fast and intelligent documentation generation utilizing Groq's high-speed inference engine.
- **Interactive UI**: A Streamlit dashboard allowing drag-and-drop file uploads or scanning of a local directory.
- **Multiple Output Formats**:
  - **Markdown**: Beautiful, human-readable documentation with tables and code snippets.
  - **Swagger / OpenAPI JSON**: Raw structured JSON ready to be used with standard OpenAPI tools.
  - **Integration Code**: Ready-to-copy Axios/Fetch/Curl snippets for frontend developers.
- **Performance Optimized**: Generates documentation concurrently to significantly reduce processing latency.

## 🛠️ System Architecture

1. **The Ingestion Layer**: Parses `.py`, `.js`, `.ts` files or `.zip` archives. Extracts metadata like HTTP methods, paths, logic traces, and type hints.
2. **The Contextual Memory**: Chunks code into functional blocks and creates semantic embeddings using ChromaDB.
3. **The Inference Engine**: Uses Groq LLM with specialized Chain-of-Thought prompts acting as a "Senior Technical Writer" to format the data into markdown and OpenAPI JSON.

## ⚙️ Installation

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd AutoDoc-AI
   ```

2. **Set up a virtual environment (optional but recommended):**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables:**
   Create a `.env` file in the root directory and configure the following variables:
   ```env
   GROK_API_KEY=your_groq_api_key
   GROK_API_BASE=https://api.groq.com/openai/v1
   GROK_MODEL=llama-3.1-8b-instant
   OFFLINE_MODE=0  # Set to 1 to enable strict offline guardrails
   ```

## 🏃 Usage

Start the Streamlit application:

```bash
streamlit run app.py
```

1. Open the provided Local URL in your web browser (usually `http://localhost:8501`).
2. Upload your source files (`.py`, `.js`, `.ts`, or `.zip`) or provide an absolute path to your local project directory.
3. Click the **Generate** button.
4. Preview the generated documentation across the **Markdown**, **Swagger/JSON**, and **Integration** tabs.
5. Export the documentation as `README.md` or `swagger.json` directly from the UI.

## 🔒 Privacy & Security

AutoDoc AI was designed with privacy in mind. When configured appropriately, it aims to keep your proprietary source code on your machine while still benefiting from advanced AI generation techniques. (Note: Using the Groq API will send necessary code snippets to the Groq cloud for processing. Please ensure this complies with your security policies.)
