## Context

The repository currently contains the NLQ-to-SQL PoC brief, OpenSpec configuration, and Codex helper tooling, but no runnable application code. The PoC requires a FastAPI backend that can accept Excel uploads, load spreadsheet data into a SQLite database, generate and validate SQL through LangChain-backed model calls, execute validated SQLite-compatible SQL, and format results into a user-readable chat response. It also requires a React frontend with two user-facing pages: Excel upload and chatbot interaction.

The first implementation step should establish the project structure, local development commands, API boundary, and test layout without overcommitting to final SQL or model orchestration internals. The scaffold must leave clear module boundaries for ingestion, schema extraction, SQL validation, query execution, and response formatting.

## Goals / Non-Goals

**Goals:**

- Create a runnable backend scaffold under `backend/` using FastAPI.
- Create a runnable frontend scaffold under `frontend/` using React and Sass.
- Add route-level contracts for `POST /api/documents` and `POST /api/message`.
- Add tests and fixtures structure for backend behavior and future integration coverage.
- Add environment and README documentation for local development setup.
- Keep uploaded files, generated databases, model traces, and secrets out of version control.

**Non-Goals:**

- Implement the complete production NLQ-to-SQL agent behavior.
- Build durable multi-user storage, authentication, authorization, or deployment automation.
- Support non-Excel upload formats.
- Guarantee final Frutiger Aero visual polish beyond establishing the frontend structure and styling foundation.

## Decisions

1. Use FastAPI as the backend application boundary.

   Rationale: The brief explicitly calls for FastAPI, and it maps cleanly to the two required HTTP endpoints. The scaffold should expose an application factory or app module that can be served with `uvicorn backend.main:app --reload`.

   Alternative considered: A minimal script-only backend. This would slow later API and test work because endpoints, dependency injection, and validation would need to be added after the fact.

2. Organize backend modules by workflow responsibility.

   Rationale: The NLQ-to-SQL flow crosses several concerns. Separate modules for API routes, document ingestion, database/session handling, schema extraction, SQL generation, SQL validation, SQL execution, and response formatting keep the scaffold ready for incremental implementation and targeted tests.

   Alternative considered: One large route module. This is faster initially but makes the query pipeline harder to test and replace.

3. Use one local generated SQLite database as the PoC execution target.

   Rationale: The user flow requires uploaded Excel data to become queryable SQL tables, and SQLite is the selected database for this PoC. A single generated SQLite database containing all ingested tables keeps the PoC self-contained and gives the SQL generation, validation, and execution layers one shared query target without requiring an external database service.

   Alternative considered: In-memory tables only. This simplifies cleanup but makes debugging and fixture-based tests less transparent. Per-upload or per-browser-session databases were also considered, but they add routing and state-selection complexity that is unnecessary for the initial PoC. A server database such as PostgreSQL was also considered unnecessary for the PoC because it would add setup and operational overhead.

4. Use React routing for upload and chat pages.

   Rationale: The frontend must provide two distinct workflows. Route-level separation keeps upload state and chat state clear while preserving a simple user journey.

   Alternative considered: A single-page conditional view. This is acceptable for a throwaway demo but is less aligned with the requested two-page frontend.

5. Document exact versions and local commands in project manifests and READMEs.

   Rationale: The repository currently has no runnable commands. Adding manifests and README guidance with the requested technology versions gives future changes a stable baseline for development and CI.

   Alternative considered: Leave command documentation for later. That would make the scaffold harder to verify and use.

6. Standardize model credentials on `ANTROPIC_API_KEY`.

   Rationale: The backend runtime will read model credentials from `ANTROPIC_API_KEY`, and `ANTROPIC_API_KEY` is the agreed variable for LangChain-backed model calls in this PoC. Documentation and example configuration should name the variable without including a real value. OpenSpec authors, agents, tests, and validation must follow `openspec/policy.md` and must not read `.env` files or system/process environment variables to discover secret values.

   Alternative considered: Delay provider configuration until full model orchestration. That would leave the scaffold without the secret contract needed by follow-up implementation.

7. Return job-like upload status for ingestion.

   Rationale: Larger spreadsheets may take long enough that the upload API should report ingestion state instead of only returning a binary success response. A job-like response keeps the endpoint usable for small files while preserving a path to queued or background processing for larger workbooks.

   Alternative considered: Synchronous ingestion-only responses. This is simpler but would make large spreadsheet handling less predictable and harder for the frontend to represent.

## Risks / Trade-offs

- Requested package versions may not exist or may be unavailable in the local package indexes -> Keep manifests explicit and verify installs during implementation; if a version is unavailable, document the blocker and choose the nearest compatible version only with a clear note.
- Excel ingestion can create unsafe or invalid SQL identifiers from spreadsheet names and headers -> Centralize identifier normalization and keep raw names mapped to generated table/column names.
- Model-generated SQL can be unsafe even after validation -> Restrict execution to read-only statements and reject unsafe SQL before database execution.
- Uploaded files and generated SQLite databases can leak user data -> Store them only in ignored local runtime paths and document the retention behavior.
- Frutiger Aero styling can become decorative at the expense of usability -> Establish the visual direction through Sass tokens and reusable layout components while keeping upload and chat workflows direct.

## Migration Plan

1. Add backend, frontend, test, fixture, and documentation scaffolding in one change.
2. Verify the backend app starts and exposes the required route placeholders.
3. Verify the frontend app starts and renders upload and chat routes.
4. Verify initial tests run locally.
5. Rollback by removing the new scaffold directories and manifests if the generated app structure blocks follow-up implementation.

## Resolved Questions

- Model credentials are read by the backend runtime from `ANTROPIC_API_KEY`; OpenSpec work must not inspect `.env` files or system/process environment values for secrets.
- Uploaded workbook data is loaded into a single generated SQLite database containing all tables.
- The upload endpoint returns a job-like ingestion status so larger spreadsheets can be represented without blocking only on synchronous completion.
