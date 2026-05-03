# document-upload Specification

## Purpose
TBD - created by archiving change ns-001. Update Purpose after archive.
## Requirements
### Requirement: Excel documents can be uploaded

The system SHALL expose `POST /api/documents` to accept one or more Excel files for the PoC ingestion flow.

#### Scenario: Successful Excel upload returns ingestion status

- **WHEN** a client submits a multipart request containing one or more supported Excel files
- **THEN** the endpoint returns an accepted or successful response
- **AND** the response contains a job-like ingestion status
- **AND** the response identifies whether ingestion is queued, processing, completed, or failed

#### Scenario: Upload request has no files

- **WHEN** a client submits a document upload request without files
- **THEN** the endpoint returns HTTP 400
- **AND** the response explains that at least one Excel file is required

#### Scenario: Upload request includes unsupported file type

- **WHEN** a client submits a document upload request containing a non-Excel file
- **THEN** the endpoint returns HTTP 400
- **AND** the response explains that only Excel files are supported

### Requirement: Uploaded workbooks are prepared for SQL ingestion

The system SHALL provide an ingestion boundary that loads uploaded Excel workbook data into SQL-ready table structures backed by a single generated SQLite database.

#### Scenario: Workbook tables are discovered

- **WHEN** a supported Excel workbook is processed by the ingestion layer
- **THEN** the system extracts table names and field structures needed for SQL prompt context
- **AND** the workbook data is loadable into the shared generated SQLite database
- **AND** the extracted structures are available to downstream SQL generation and validation components

#### Scenario: Multiple workbook tables share one database

- **WHEN** one or more valid workbooks are ingested
- **THEN** all extracted SQL tables are created in the same generated SQLite database
- **AND** downstream query execution uses that generated SQLite database as its query target

#### Scenario: Invalid workbook fails ingestion

- **WHEN** an uploaded Excel workbook cannot be parsed
- **THEN** the system returns or raises a controlled ingestion error
- **AND** the error does not expose local filesystem paths or secret configuration values

### Requirement: Uploaded document data is stored only in local runtime paths

The system SHALL store uploaded spreadsheets and generated SQLite database files in local runtime paths that are excluded from version control.

#### Scenario: Upload creates runtime artifacts

- **WHEN** a valid upload is accepted
- **THEN** any persisted uploaded file or generated SQLite database artifact is written under an ignored runtime directory
- **AND** the artifact path is not committed as source-controlled project content

