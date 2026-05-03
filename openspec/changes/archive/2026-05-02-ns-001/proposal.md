## Why

The PoC needs a runnable application foundation before the natural-language-to-SQL workflow can be implemented. Creating the backend and frontend structure now establishes the API boundaries, module layout, and test surfaces needed for upload, ingestion, SQL generation, validation, execution, and user-facing chat.

## What Changes

- Add a backend FastAPI project structure for document upload, Excel ingestion, SQLite database access, SQL generation, SQL validation, and response formatting.
- Add a frontend React project structure with routes for Excel upload and chatbot interaction using the requested Frutiger Aero visual direction.
- Define the initial API contract for `POST /api/documents` and `POST /api/message`, including job-like upload status for spreadsheet ingestion.
- Add configuration and test scaffolding so future behavioral work can be implemented behind stable module boundaries.
- Document local development commands and required environment variables once package manifests are introduced.

## Capabilities

### New Capabilities

- `application-scaffold`: Defines the repository structure, development setup, and baseline runnable backend/frontend projects.
- `document-upload`: Covers accepting Excel files through `POST /api/documents`, validating upload inputs, and preparing files for ingestion.
- `chat-query-api`: Covers accepting natural-language messages through `POST /api/message` and returning AI-readable responses.

### Modified Capabilities

- None.

## Impact

- Affected code: new `backend/`, `frontend/`, and `tests/` directories.
- Affected APIs: new `POST /api/documents` and `POST /api/message` endpoints.
- Dependencies: Python 3.14.4, FastAPI 0.136.1, React 19.2.5, LangChain 1.12.7, `langchain-antropic` 1.4.2, and Sass 1.99.0 as requested by the PoC brief.
- Systems: local development environment, uploaded spreadsheet handling, one generated SQLite database containing all ingested tables, and model-provider configuration through `ANTROPIC_API_KEY`.
