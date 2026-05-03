# chat-query-api Specification

## Purpose
TBD - created by archiving change ns-001. Update Purpose after archive.
## Requirements
### Requirement: Chat messages can be submitted

The system SHALL expose `POST /api/message` to accept a natural-language user message and return a user-readable response.

#### Scenario: Successful chat request

- **WHEN** a client submits a JSON body containing a non-empty `message` string
- **THEN** the endpoint returns HTTP 200
- **AND** the response body contains a `response` string

#### Scenario: Chat request has invalid body

- **WHEN** a client submits a chat request without a non-empty `message` string
- **THEN** the endpoint returns a client error response
- **AND** the response explains that `message` is required

### Requirement: Query orchestration boundary exists

The system SHALL provide a backend orchestration boundary that uses a Sonnet 4.6-backed agent to create SQLite-compatible SQL, validate SQL against known table structures through a model prompt, repair invalid SQL when possible, execute eligible SQL against SQLite, and request a model-backed readable answer from query results.

#### Scenario: Message pipeline uses table structure context

- **WHEN** the message orchestration receives a user question
- **THEN** the agent calls a SQL query creation tool with the user question
- **AND** the query creation tool builds a system prompt containing NLQ-to-SQL instructions, available Excel table names, and field structures
- **AND** the query creation tool sends that system prompt and the user question to Sonnet 4.6
- **AND** the generated SQL targets SQLite-compatible read-only syntax
- **AND** the generated SQL is passed through SQL validation before execution

#### Scenario: Valid generated SQL is executed

- **WHEN** the SQL validation tool prompts Sonnet 4.6 and confirms that generated SQL has valid format, known table names, known field names, and no unsafe operation
- **THEN** the validation result marks `is_validated` as true
- **AND** the validated SQL is eligible for execution against the generated SQLite database

#### Scenario: Invalid generated SQL is corrected before execution

- **WHEN** the SQL validation tool prompts Sonnet 4.6 and identifies invalid SQL format, unknown table names, or unknown field names in generated SQL
- **THEN** the validation tool sends a validation system prompt containing NLQ-to-SQL instructions, available table structures, the current user question, conversation context, and invalid SQL to Sonnet 4.6
- **AND** the validation result marks `is_validated` as false
- **AND** the validation result returns `fix_sql_query` containing the repaired SQL when a repair is produced
- **AND** only repaired SQL that passes a minimal local read-only safety gate is eligible for execution

#### Scenario: Invalid SQL cannot be corrected

- **WHEN** generated SQL is invalid and the validation tool cannot produce a repaired SQL query that passes validation
- **THEN** the system rejects the query before database execution
- **AND** the chat response communicates that the query could not be validated against the uploaded data

### Requirement: Unsafe SQL is rejected

The system SHALL reject unsafe SQL before execution.

#### Scenario: Generated SQL contains unsafe operation

- **WHEN** a generated or fixed SQL query contains a write, schema mutation, multi-statement, or destructive operation
- **THEN** the system rejects the query before database execution
- **AND** the chat response communicates that the requested operation cannot be performed

### Requirement: Query results are formatted for the user

The system SHALL send SQL execution results to a Sonnet 4.6-backed inference step that converts the user question, executed SQL, and query rows into a natural-language response suitable for the chatbot UI.

#### Scenario: SQL execution returns rows

- **WHEN** a validated SQL query executes successfully and returns result rows
- **THEN** the response inference step receives the original user question, the executed SQL query, and bounded query result rows
- **AND** the response inference step sends those inputs to Sonnet 4.6
- **AND** the API returns a readable `response` string based only on the provided query result

#### Scenario: SQL execution returns no rows

- **WHEN** a validated SQL query executes successfully and returns no rows
- **THEN** the API returns a readable `response` string that explains no matching data was found

### Requirement: Model credentials are runtime configuration only

The system SHALL read the Sonnet 4.6 API credential from the documented runtime environment configuration without requiring tests or OpenSpec validation to access a real secret value.

#### Scenario: Model-backed chat runs with configured credential

- **WHEN** the backend handles a chat request in a runtime environment with the documented API key variable configured
- **THEN** the model client can call Sonnet 4.6 through the configured credential
- **AND** the credential value is not returned in API responses, logs, test fixtures, or OpenSpec artifacts

#### Scenario: Tests use model doubles

- **WHEN** backend tests exercise query creation, validation repair, or response inference
- **THEN** the tests use mocks, fakes, or explicit test-only placeholders
- **AND** the tests do not require a real model API key to be present
