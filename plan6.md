# Step 6 Implementation Instructions - Hardening, Offline Guard, Cache Management, Tests

## Goal
Add non-functional safeguards: offline enforcement, cache management, logging, and testing coverage to ensure stability and compliance with the PRD.

## Scope (Step 6 Only)
- Offline guard that detects and blocks network calls.
- Cache management for vector store and model sessions.
- Structured logging for errors and pipeline stages.
- Basic test suite for critical paths.

## Offline Guard
### Requirements
- The system must operate fully offline.
- If a network call is detected, raise a user-visible alert and stop the operation.

### Implementation Approach
- Add a guard utility in `utils/offline_guard.py`:
  - Monkey-patch `requests` and `httpx` to raise an exception when used.
  - Optionally block `socket.create_connection` to catch lower-level calls.
- Initialize the guard at app startup (top of `app.py`).
- On violation, show a Streamlit error and halt via `st.stop()`.

## Cache Management
### Requirements
- Clear Cache button must release memory between runs.

### Implementation Approach
- In `vector_store.py`, ensure `reset_collection()` deletes or recreates the ChromaDB collection.
- In `generator.py`, clear any cached model clients or memory references if present.
- In `app.py`, Clear Cache should:
  - `st.session_state.clear()`
  - call `reset_collection()`
  - show confirmation message

## Logging
### Requirements
- Log parsing, embedding, retrieval, and generation errors.
- Use structured logs for easier debugging.

### Implementation Approach
- Add `utils/logger.py` with a `get_logger(name)` helper.
- Use Python `logging` module with JSON-style messages.
- Log key events: upload, parse success/fail, embed count, retrieval results count, generation success/fail.

## Tests
### Required Tests
- Offline guard test: verify network call raises exception.
- Vector store reset test: collection recreated and empty.
- Parser + generator pipeline smoke test (mock LLM).

### Test Strategy
- Use `pytest`.
- Mock network libraries and LLM calls.
- Keep tests deterministic and fast.

## Done Criteria
- Network calls are blocked with a user alert.
- Clear Cache reliably resets vector store and session state.
- Logging captures key pipeline events.
- Core tests pass consistently.

## Non-Goals in Step 6
- No feature additions to parsing or generation logic.
- No UI redesign beyond error messaging.
