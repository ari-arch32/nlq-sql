## Why

The current chat query flow uses hardcoded SQL-generation behavior, which blocks the PoC from exercising the intended model-driven natural-language-to-SQL workflow. This change moves query creation, validation, correction, and result explanation behind an agent workflow backed by Sonnet 4.6.

## What Changes

- Replace the hardcoded SQL generation behavior with an agent that can call SQL query creation and SQL query validation tools.
- Add a query creation tool that builds a system prompt from NLQ instructions and available table structures, then sends that prompt plus the user's message to Sonnet 4.6.
- Add a query validation tool that checks SQL format, table names, and fields before execution.
- Allow the validation tool to call Sonnet 4.6 to repair invalid SQL and return `is_validated: false` with `fix_sql_query`.
- Ensure only validated SQL or corrected valid SQL can be executed against the generated SQLite database.
- Send executed SQL results to a model-backed inference step that produces the final user-facing answer.
- Configure model access through the documented environment variable without storing or exposing secret values.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `chat-query-api`: The chat query orchestration requirements change from a generic generation/validation boundary to an explicit Sonnet 4.6 agent workflow with query creation, validation, correction, execution, and inference response steps.

## Impact

- Affected backend modules include SQL generation, SQL validation, SQL orchestration, response formatting, chat route integration, and runtime settings.
- Tests must cover agent tool sequencing, prompt construction, validation/correction behavior, unsafe SQL rejection, execution eligibility, and model-free test doubles.
- Documentation must identify the required model API key environment variable without reading or exposing real secrets.
