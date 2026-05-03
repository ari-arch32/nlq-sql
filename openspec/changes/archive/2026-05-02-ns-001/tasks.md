## 1. Backend Scaffold

- [x] 1.1 Create the `backend/` package layout with FastAPI entrypoint, route modules, settings, ingestion, SQLite database, SQL generation, SQL validation, SQL execution, and response formatting modules.
- [x] 1.2 Add backend dependency and tooling files with the requested Python, FastAPI, LangChain, and provider package versions where available.
- [x] 1.3 Implement the FastAPI app wiring so `uvicorn backend.main:app --reload` starts without import errors.
- [x] 1.4 Add ignored runtime directories for uploaded spreadsheets, the generated SQLite database, and model traces.

## 2. Document Upload

- [x] 2.1 Implement `POST /api/documents` to accept multipart Excel uploads and return a job-like ingestion status for valid requests.
- [x] 2.2 Validate upload requests and return HTTP 400 for missing files or unsupported file types.
- [x] 2.3 Add an ingestion boundary that parses supported Excel workbooks into table metadata and field structures backed by one generated SQLite database containing all tables.
- [x] 2.4 Ensure ingestion errors are controlled and do not expose local paths or secret configuration values.

## 3. Chat Query API

- [x] 3.1 Implement `POST /api/message` request and response schemas for a non-empty `message` string and `{ "response": "string" }` output.
- [x] 3.2 Add query orchestration interfaces for SQLite-compatible SQL generation, SQL validation, SQLite execution, and response formatting.
- [x] 3.3 Add SQL safety validation that rejects writes, schema mutations, destructive operations, and multi-statement queries before execution.
- [x] 3.4 Return readable chat responses for successful result rows, empty result sets, invalid generated SQL, and unsafe SQL rejection.

## 4. Frontend Scaffold

- [x] 4.1 Create the `frontend/` React project structure with route-level views for Excel upload and chatbot interaction.
- [x] 4.2 Add frontend dependency and tooling files with the requested React and Sass versions where available.
- [x] 4.3 Add Sass entry points, shared visual tokens, and reusable layout components for the Frutiger Aero direction.
- [x] 4.4 Wire upload and chat UI views to the documented backend endpoints with basic loading, success, and error states.

## 5. Tests and Documentation

- [x] 5.1 Add backend tests for app startup, upload success, missing file rejection, unsupported file rejection, chat message validation, and unsafe SQL rejection.
- [x] 5.2 Add representative Excel fixtures under `tests/fixtures/` for ingestion and schema extraction coverage.
- [x] 5.3 Add frontend smoke or component tests for the upload and chat routes.
- [x] 5.4 Document backend start, frontend start, backend test, frontend lint or test commands, and `ANTROPIC_API_KEY` without real secrets, following `openspec/policy.md`.
- [x] 5.5 Run OpenSpec validation and the available backend/frontend verification commands.
