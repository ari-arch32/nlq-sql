## Why

Assistant responses can contain Markdown, but the current frontend renders message text as plain text. This prevents lists, tables, emphasis, code, and other model-formatted answers from appearing correctly in the chat UI.

## What Changes

- Render assistant message content through a Markdown-to-React renderer in the chat interface.
- Add `react-markdown` to the frontend dependencies if it is not already present.
- Preserve user messages as plain text so user-provided Markdown is not unexpectedly transformed.
- Style rendered Markdown inside assistant message bubbles so common elements remain readable and fit the existing chat layout.
- Add frontend test coverage proving Markdown assistant responses render as HTML.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `application-scaffold`: The frontend chatbot page requirements change to include rendering model Markdown responses as HTML in the chat conversation.

## Impact

- Affected frontend files include the chat route component, chat styling, package dependency metadata, and chat route tests.
- No backend API contract changes are required because `POST /api/message` continues returning a `response` string.
- The frontend dependency set may change by adding `react-markdown`.
