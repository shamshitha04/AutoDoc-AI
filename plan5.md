# Step 5 Implementation Instructions - Final UI Polishing and Export

## Goal
Connect backend pipeline to Streamlit UI and deliver a polished documentation preview with export functionality.

## Scope (Step 5 Only)
- Wire Streamlit buttons to parser, vector store, and generator.
- Add progress visualization and status messages.
- Render Markdown and OpenAPI JSON in tabs.
- Add export buttons for README.md and swagger.json.
- Implement Clear Cache behavior.

## UI Wiring Requirements
### File Upload
- Accept `.py`, `.js`, `.ts`, and `.zip`.
- Support multiple files.
- If ZIP, extract safely to an in-memory temp directory and filter allowed types.

### Generate Flow
- When user clicks "Generate":
  1. Validate files.
  2. Parse files -> routes.
  3. Chunk + embed -> vector index.
  4. Retrieve context per route.
  5. Generate Markdown + OpenAPI JSON.
  6. Store outputs in session state.

### Progress Visualization
- Use a progress bar with steps:
  - Parsing Code
  - Building Vector Index
  - Generating Docs
- Display status messages in the sidebar or main area.

## Tabs Rendering
- Tab 1: Markdown view (rendered via `st.markdown`).
- Tab 2: Swagger/JSON view (rendered with `st.code` + `language="json"`).
- Tab 3: Integration view (render Axios/Fetch snippets from generator output).

## Export Functionality
- Provide two buttons:
  - "Export README.md" -> downloads markdown output.
  - "Export swagger.json" -> downloads OpenAPI JSON output.
- Use `st.download_button` with the generated content.

## Clear Cache
- Add "Clear Cache" button.
- On click:
  - Clear Streamlit session state.
  - Reset ChromaDB collection (call `reset_collection`).
  - Show confirmation toast or status.

## Error Handling
- If parsing returns no routes, show user-friendly warning.
- If generation fails, surface error with clear message.
- Ensure the app does not crash on invalid ZIPs.

## Tests
- Manual smoke test:
  - Upload sample FastAPI file and confirm markdown appears.
  - Confirm JSON tab shows valid JSON.
  - Confirm download buttons produce files.
  - Confirm Clear Cache resets state.

## Done Criteria
- UI works end-to-end for a sample file.
- Users can preview Markdown/JSON/Integration outputs.
- Export buttons produce correct files.
- Clear Cache resets all state and collections.

## Non-Goals in Step 5
- No new parsing or vector store features.
- No redesign beyond layout refinement.
