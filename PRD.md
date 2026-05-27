📘 Product Requirements Document: AutoDoc AI (v1.0)
1. Executive Summary
AutoDoc AI is a privacy-first, local-only developer tool designed to eliminate "documentation debt." It transforms raw backend source code into interactive, standardized API documentation. By utilizing local LLMs and Abstract Syntax Tree (AST) parsing, it ensures that sensitive proprietary code never leaves the developer's machine.
________________________________________
2. System Architecture & Component Breakdown
A. The Ingestion Layer (The "Eyes")
•	Multi-File Support: Capability to handle single .py or .js files or a directory/ZIP upload.
•	Syntax Tree Analysis: Instead of simple text reading, the system must use AST (for Python) or Tree-sitter (for JS/TS). This allows the system to identify "Decorators" (e.g., @app.route), "Function Signatures," and "Docstrings" as distinct logical entities.
B. The Contextual Memory (The "Library")
•	Vector Database (ChromaDB): Acts as the long-term memory. It stores embeddings of the codebase and a "Gold Standard" library of documentation templates.
•	Semantic Retrieval: When the AI documents a specific endpoint, the RAG (Retrieval-Augmented Generation) engine must look for related data models (Pydantic classes, SQLAlchemy models) in the database to accurately describe the request/response bodies.
C. The Inference Engine (The "Writer")
•	Ollama Integration: The system orchestrates calls to a locally running Llama 3 or Mistral model.
•	Chain-of-Thought Prompting: The engine doesn't just "write"; it first identifies the route, then fetches related models, then predicts status codes, and finally formats the Markdown.
________________________________________
3. Detailed Functional Requirements
Phase 1: Deep Code Parsing (The Instructions)
1.	Extract HTTP Metadata: Identify the Method (GET, POST, etc.), Path (/api/v1/users), and specific framework-specific traits (FastAPI Depends, Flask request.form).
2.	Logic Trace: Scan the function body for return statements and exception raises to automatically suggest "Error Responses" (404, 500, 401).
3.	Type Hint Mapping: Map Python type hints (int, str, List[UserSchema]) to OpenAPI data types.
Phase 2: RAG & Embedding Strategy
1.	Chunking Strategy: Code should be chunked by "Functional Block." A single chunk should include a route handler and its immediately preceding comments.
2.	Embedding Generation: Use a code-specialized embedding model (like nomic-embed-text) to ensure the vector search understands that a "User" model in models.py is related to a get_user function in routes.py.
3.	Persistence: The ChromaDB instance should be refreshed per session to ensure the documentation reflects the current state of the uploaded code.
Phase 3: The Generation Pipeline
1.	System Prompting: Define a "Persona" for the LLM as a Senior Technical Writer who is obsessed with the OpenAPI 3.0 specification.
2.	Output Formatting: The LLM must output structured Markdown with specific sections: Header, Parameters Table, Body Schema, and Curl/Axios code snippets.
3.	JSON Validation: A secondary "checker" pass to ensure that any generated Swagger/OpenAPI JSON is syntactically valid and parsable by standard tools.
________________________________________
4. User Interface (Streamlit) Requirements
A. The Dashboard
•	File Dropzone: A clear area for dragging and dropping source code.
•	Progress Visualization: A status bar showing "Parsing Code," "Building Vector Index," and "Generating Docs."
B. The Documentation Previewer
•	Tabbed Interface:
o	Tab 1 (Markdown): A beautiful, rendered view of the documentation.
o	Tab 2 (Swagger/JSON): The raw code for the OpenAPI spec.
o	Tab 3 (Integration): Ready-to-copy Axios/Fetch code for frontend developers.
•	Syntax Highlighting: Ensure code snippets within the docs are properly highlighted based on the language.
________________________________________
5. Non-Functional & Safety Requirements
•	Zero-Network Latency: The system must function entirely offline. If a network call is detected, the system should raise an alert.
•	Memory Management: Since LLMs and Vector DBs are RAM-intensive, the system must include a "Clear Cache" button to release memory between different project generations.
•	Hallucination Guardrails: The prompt must strictly forbid the LLM from creating endpoints that do not exist in the AST-parsed data.
________________________________________
6. Step-by-Step Execution Guide for your AI Assistant
Step 1: Environment & Scaffolding Instruct your AI to build the directory structure and the configuration files. Focus on the requirements.txt and a basic Streamlit skeleton that can handle file uploads.
Step 2: The Parsing Logic Focus entirely on the parser.py. Do not move to AI generation until the parser can successfully turn a .py file into a clean list of dictionaries containing route information. This is the foundation; if this is shaky, the AI will hallucinate.
Step 3: The Vector Store Setup Implement the ChromaDB integration. Instruct the AI to write logic that "feeds" the results from Step 2 into the vector database. Ensure it handles "Embeddings" using the Ollama local API.
Step 4: The LLM Prompt Engineering This is the most critical part. Instruct the AI to write a robust LangChain prompt. The prompt needs to include "Context" (from the Vector DB) and "Extracted Data" (from the Parser). Demand that the output be in GitHub-Flavored Markdown.
Step 5: Final UI Polishing Connect the backend logic to the Streamlit buttons. Add the "Export" functionality so the generated text can be saved as README.md or swagger.json.

