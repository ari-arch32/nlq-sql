## ADDED Requirements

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

The system SHALL provide a backend orchestration boundary for generating SQLite-compatible SQL, validating SQL against known table structures, executing validated SQL against SQLite, and formatting query results into a readable answer.

#### Scenario: Message pipeline uses table structure context

- **WHEN** the message orchestration receives a user question
- **THEN** the SQL generation step receives the user question with available Excel table names and field structures
- **AND** the SQL generation step targets SQLite-compatible syntax
- **AND** the generated SQL is passed through SQL validation before execution

#### Scenario: Invalid generated SQL is corrected before execution

- **WHEN** the SQL validation step identifies table, field, or type inconsistencies in generated SQL
- **THEN** the validation step returns a fixed SQL query or marks the query as invalid
- **AND** only valid or fixed valid SQL is eligible for execution

### Requirement: Unsafe SQL is rejected

The system SHALL reject unsafe SQL before execution.

#### Scenario: Generated SQL contains unsafe operation

- **WHEN** a generated or fixed SQL query contains a write, schema mutation, multi-statement, or destructive operation
- **THEN** the system rejects the query before database execution
- **AND** the chat response communicates that the requested operation cannot be performed

### Requirement: Query results are formatted for the user

The system SHALL convert SQL execution results into a natural-language response suitable for the chatbot UI.

#### Scenario: SQL execution returns rows

- **WHEN** a validated SQL query executes successfully and returns result rows
- **THEN** the response formatting step receives the query result
- **AND** the API returns a readable `response` string based on the result

#### Scenario: SQL execution returns no rows

- **WHEN** a validated SQL query executes successfully and returns no rows
- **THEN** the API returns a readable `response` string that explains no matching data was found
