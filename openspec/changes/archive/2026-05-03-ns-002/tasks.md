## 1. Model Client Setup

- [x] 1.1 Add a backend model client abstraction for Sonnet 4.6 requests with injectable fake implementations for tests.
- [x] 1.2 Add the concrete Anthropic-backed adapter that reads the documented API key setting without exposing the secret value.
- [x] 1.3 Update backend dependency configuration if a provider SDK is needed, and document the install/start impact.

## 2. Prompt and Tool Implementation

- [x] 2.1 Add reusable prompt builders for SQL creation, SQL repair, and final answer inference using persona, task, schema context, output contract, and validation criteria sections.
- [x] 2.2 Replace the hardcoded `SQLGenerator` behavior with a query creation tool that sends schema-aware SQL creation prompts to Sonnet 4.6.
- [x] 2.3 Extend SQL validation to check read-only SQL format plus known table names and known field names from ingested metadata.
- [x] 2.4 Add a query validation tool that returns structured validation output with `is_validated`, accepted SQL, validation reason, and `fix_sql_query` when repair is produced.
- [x] 2.5 Ensure repaired SQL is revalidated locally before it can be executed.

## 3. Orchestration and Response Flow

- [x] 3.1 Update `QueryOrchestrator` to run query creation, validation/repair, SQLite execution, and final answer inference in sequence.
- [x] 3.2 Return a controlled chat response when model calls fail, credentials are missing, validation fails, or repaired SQL remains invalid.
- [x] 3.3 Replace static row-preview formatting with a model-backed inference component that receives the user question, executed SQL, and bounded result rows.
- [x] 3.4 Preserve the existing `POST /api/message` response contract with a `response` string.

## 4. Tests and Documentation

- [x] 4.1 Add tests for SQL creation prompt construction and model client injection without live credentials.
- [x] 4.2 Add tests for table and field validation, invalid SQL repair, failed repair rejection, and unsafe-query rejection.
- [x] 4.3 Add orchestration tests covering valid generated SQL, repaired SQL execution, execution failures, no-row responses, and model-backed answer inference.
- [x] 4.4 Update documentation for the required model API key environment variable and clarify that tests use fakes/placeholders.
- [x] 4.5 Run `python -m pytest` and `openspec validate ns-002 --strict`.
