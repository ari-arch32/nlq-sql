## MODIFIED Requirements

### Requirement: Frontend scaffold is runnable

The system SHALL provide a React frontend scaffold under `frontend/` that can be started locally and presents separate upload and chatbot pages, with chatbot assistant responses rendered from Markdown into HTML.

#### Scenario: Start frontend application

- **WHEN** a developer runs the documented frontend development command
- **THEN** the React application starts without import errors
- **AND** the application defines navigable views for Excel upload and chatbot interaction

#### Scenario: Frontend styling foundation exists

- **WHEN** a developer inspects the frontend source tree
- **THEN** the source tree includes Sass styling entry points for the requested Frutiger Aero visual direction
- **AND** shared styling variables or tokens are available for reuse across upload and chat views

#### Scenario: Assistant Markdown response is rendered

- **WHEN** the chatbot receives an assistant response string containing Markdown formatting
- **THEN** the chat conversation renders the assistant response as HTML using a React Markdown renderer
- **AND** Markdown elements such as paragraphs, emphasis, lists, inline code, and code blocks are readable within the assistant message layout

#### Scenario: User message remains plain text

- **WHEN** a user submits a message containing Markdown syntax
- **THEN** the chat conversation displays the user message as the submitted text
- **AND** the user message is not transformed into rendered Markdown HTML
