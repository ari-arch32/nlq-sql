## Context

The backend already has a `QueryOrchestrator` boundary that gathers ingested table metadata, asks `SQLGenerator` for SQL, validates the SQL, executes it against SQLite, and formats rows for the chat API. The current `SQLGenerator` is intentionally hardcoded to return a conservative placeholder query. The next step is to replace that placeholder behavior with a model-backed agent workflow while preserving the existing API surface and SQLite safety constraints.

The source feature requires Sonnet 4.6 for query creation, query repair, and final answer inference. Model credentials must come from the documented environment variable name already exposed through settings, and tests must use mocks or fakes instead of real secret values or live model calls.

## Goals / Non-Goals

**Goals:**

- Introduce an agent orchestration layer that can call SQL query creation and SQL validation tools in sequence.
- Build query creation prompts from stable NLQ-to-SQL instructions plus the ingested table names and fields.
- Validate generated SQL through the validation tool by prompting Sonnet 4.6 with the SQL, user question, instructions, and schema context.
- Repair invalid SQL through that validation tool when Sonnet 4.6 determines the query has invalid format, table names, field names, or request intent.
- Execute only SQL that the model validation tool accepts or repairs, after a minimal local read-only safety gate confirms it is a single SELECT/WITH statement.
- Replace row preview formatting with a model-backed answer inference step that receives the user question, executed SQL, and query results.
- Keep model integration injectable so tests can use deterministic fakes without a real API key.

**Non-Goals:**

- Supporting write, schema mutation, destructive, or multi-statement SQL.
- Adding multi-turn conversation memory or user authentication.
- Changing upload, ingestion, or frontend API contracts beyond the chat response behavior.
- Persisting prompts, completions, traces, or uploaded spreadsheet contents outside ignored runtime paths.

## Decisions

1. Add a small model client abstraction used by SQL and response components.

   The implementation will define a backend-local client interface for Sonnet 4.6 calls and a concrete Anthropic-backed adapter that reads the existing settings field for the documented API key. This keeps the model provider behind a narrow boundary and lets tests inject deterministic responses. The alternative is calling the SDK directly from generator, validator, and formatter modules; that would duplicate credential handling and make model-free tests harder to keep reliable.

2. Keep the agent workflow inside the existing `QueryOrchestrator` boundary.

   `QueryOrchestrator.answer()` will become the pipeline coordinator: load schema metadata, run the agent/tool sequence, validate execution eligibility, execute SQLite, then request final answer inference. This preserves the current chat route contract and avoids leaking model orchestration into FastAPI routes. The alternative is introducing a new top-level chat service immediately; that adds indirection before the current backend needs it.

3. Represent query creation and validation as explicit tool classes.

   Query creation will return generated SQL from the user message and schema context. Query validation will send the generated SQL to Sonnet 4.6 with a validation system prompt and schema context, then return a structured result containing `is_validated` and `fix_sql_query` when a repair was produced. Keeping the tools explicit makes the required sequence testable. The alternative is one monolithic "generate valid SQL" method, but it would hide the contract the feature asks to expose.

4. Use prompt-builder guidance to structure system prompts.

   Prompts should define a precise persona, task, schema context, output contract, and validation criteria. Query creation prompts must require SQLite-compatible read-only SQL and structured output containing only the SQL value. Repair prompts must include the invalid SQL, the validation failure, and the same schema context, and must also return only a single repaired read-only SQL statement. Final answer prompts must receive bounded rows and produce a concise user-facing answer without exposing internal prompt details.

5. Keep only a minimal local safety gate after model validation.

   The validation logic for SQL shape, table names, field names, aliases, joins, CTEs, derived tables, functions, and casts belongs to the model validation prompt because covering SQLite semantics locally would grow into a SQL framework. Local code only verifies that the final candidate is one read-only SELECT/WITH statement before execution. If that safety gate fails, the orchestrator returns a controlled chatbot response instead of executing.

## Risks / Trade-offs

- Model responses may be malformed or include prose around SQL -> Require strict output parsing and reject outputs that do not produce exactly one eligible read-only query.
- Sonnet 4.6 may be unavailable or the API key may be missing -> Return a controlled chat response and keep tests on fake clients that do not require live credentials.
- Model validation can misjudge SQL correctness -> Keep prompt context explicit and retain a minimal read-only safety gate before execution.
- Final answer inference can hallucinate beyond query results -> Prompt the model to answer only from provided rows and include tests that ensure empty or failed query results produce bounded responses.
- Additional model calls increase latency and cost -> Keep repair calls conditional on invalid SQL and bound result rows sent to final answer inference.

## Migration Plan

1. Add model client configuration and test doubles without changing the public API.
2. Replace hardcoded SQL generation with the query creation tool and prompt builder.
3. Add model-backed SQL validation that receives the generated SQL and ingested schema metadata.
4. Wire the orchestrator to run creation, validation/repair, execution, and final answer inference.
5. Update tests and documentation, then validate with `python -m pytest` and `openspec validate ns-002 --strict`.

Rollback is limited to the backend implementation: restore the previous hardcoded generator wiring and response formatter if model-backed orchestration blocks local development.
