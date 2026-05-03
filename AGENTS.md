# Repository Guidelines

## Project Structure & Module Organization

This repository contains a PoC scaffold for a natural-language-to-SQL chatbot over uploaded Excel workbooks. `NLQ-SQL.md` is the source brief. `openspec/config.yaml` defines the spec-driven workflow. `.codex/skills/` and `.agents/skills/` contain local agent tooling support, not product code.

Keep backend, frontend, and tests separated:

- `backend/`: FastAPI app, document upload, Excel ingestion, SQLite storage/execution, SQL generation and validation, LangChain/Anthropic model orchestration, and response formatting.
- `frontend/`: Vite React app for Excel upload and chatbot UI.
- `tests/`: backend and integration tests, including Excel fixtures under `tests/fixtures/`.
- `openspec/specs/`: accepted specifications.
- `openspec/changes/`: active proposed OpenSpec changes and task lists.
- `openspec/changes/archive/`: completed archived changes.

## Build, Test, and Development Commands

Use the documented commands below:

- `openspec validate <change-id> --strict`: validate a proposed spec change before implementation.
- `python -m pip install -e ".[dev]"`: install backend dependencies with test dependencies.
- `python -m pytest`: run backend tests.
- `uvicorn backend.main:app --reload`: run the FastAPI service locally.
- `cd frontend && npm install`: install frontend dependencies.
- `cd frontend && npm run dev`: run the React frontend.
- `cd frontend && npm run test`: run frontend tests.
- `cd frontend && npm run lint`: run frontend linting.

## Coding Style & Naming Conventions

Use clear module boundaries around ingestion, schema persistence, SQL generation, SQL validation, SQL execution, model orchestration, and response formatting. Python code should use 4-space indentation, type hints for public functions, `snake_case` for modules/functions, and `PascalCase` for classes. React components should use `PascalCase`; hooks and utilities should use `camelCase`. Keep API route names aligned with the brief, such as `POST /api/documents` and `POST /api/message`.

## Testing Guidelines

Add tests with each behavioral change. Prioritize coverage for Excel parsing, schema extraction, SQL prompt construction, SQL validation, unsafe-query rejection, model-client fakes, orchestration flows, Markdown rendering, and API responses. Name Python tests `test_<feature>.py`; React tests should use `<Component>.test.tsx` or the project’s chosen convention. Include representative Excel fixtures under `tests/fixtures/`.

## Commit & Pull Request Guidelines

Git history is not currently available in this workspace, so use concise Conventional Commit-style messages: `feat: add document upload endpoint`, `test: cover SQL validator`, or `docs: update PoC flow`. Pull requests should include a summary, linked issue or OpenSpec change when applicable, test results, and screenshots for frontend changes.

## Security & Configuration Tips

Never commit API keys, uploaded user spreadsheets, generated databases, prompt traces, or model traces containing user data. Keep secrets in environment variables and document required variables with placeholders only. The current model credential variable is `ANTROPIC_API_KEY`; keep the spelling consistent with the code unless a dedicated migration updates it everywhere.

Agents and automation must not read `.env` files or inspect system/process environment variables to discover secret values. It is acceptable to verify that `.env`, `.env.*`, `backend/runtime/`, generated SQLite files, trace folders, `node_modules/`, and build output are ignored by git. When scanning for accidental secret exposure, exclude `.git/`, `.gitignore` files, dependency folders, caches, and build artifacts, then manually review matches to separate real credentials from documentation, placeholders, package integrity hashes, and variable names.
