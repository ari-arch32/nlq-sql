## ADDED Requirements

### Requirement: Backend scaffold is runnable

The system SHALL provide a FastAPI backend scaffold under `backend/` that can be started locally and exposes the API route structure required by the PoC.

#### Scenario: Start backend application

- **WHEN** a developer runs the documented backend development command
- **THEN** the FastAPI application starts without import errors
- **AND** the application includes route modules for document upload and chat message handling

#### Scenario: Backend modules are separated by responsibility

- **WHEN** a developer inspects the backend source tree
- **THEN** the source tree includes distinct modules or packages for API routes, document ingestion, database access, SQL generation, SQL validation, SQL execution, and response formatting

### Requirement: Frontend scaffold is runnable

The system SHALL provide a React frontend scaffold under `frontend/` that can be started locally and presents separate upload and chatbot pages.

#### Scenario: Start frontend application

- **WHEN** a developer runs the documented frontend development command
- **THEN** the React application starts without import errors
- **AND** the application defines navigable views for Excel upload and chatbot interaction

#### Scenario: Frontend styling foundation exists

- **WHEN** a developer inspects the frontend source tree
- **THEN** the source tree includes Sass styling entry points for the requested Frutiger Aero visual direction
- **AND** shared styling variables or tokens are available for reuse across upload and chat views

### Requirement: Development documentation exists

The system SHALL document local development setup, test commands, and required environment variables for the scaffolded backend and frontend.

#### Scenario: Developer follows setup documentation

- **WHEN** a developer reads the repository or project README files
- **THEN** the documentation lists backend start, frontend start, backend test, and frontend lint or test commands
- **AND** the documentation identifies `ANTROPIC_API_KEY` as a required environment variable without exposing a secret value
- **AND** the documentation follows `openspec/policy.md` by not requiring agents or validation steps to read `.env` files or system/process environment variables for secret values

### Requirement: Runtime artifacts are excluded from version control

The system SHALL exclude secrets, uploaded spreadsheets, generated databases, and model traces from version control.

#### Scenario: Runtime paths are ignored

- **WHEN** runtime upload, database, or trace paths are created during local development
- **THEN** those paths are covered by ignore rules
- **AND** example configuration files do not contain real credentials
