## 1. Dependency Setup

- [x] 1.1 Add `react-markdown` to the frontend dependencies if it is not already installed.
- [x] 1.2 Update frontend dependency lock metadata after installing the package.

## 2. Chat Rendering

- [x] 2.1 Update the chat route to render assistant message text with `react-markdown`.
- [x] 2.2 Preserve user message rendering as plain text.
- [x] 2.3 Keep raw HTML rendering disabled by relying on `react-markdown` safe defaults.

## 3. Styling

- [x] 3.1 Add scoped chat message styles for rendered Markdown paragraphs, emphasis, lists, inline code, and code blocks.
- [x] 3.2 Ensure rendered Markdown content wraps or scrolls within the existing assistant message layout on narrow screens.

## 4. Tests and Validation

- [x] 4.1 Add frontend tests proving assistant Markdown renders as semantic HTML.
- [x] 4.2 Add or update tests proving user Markdown syntax remains plain text.
- [x] 4.3 Run the frontend test suite.
- [x] 4.4 Run `openspec validate ns-003 --strict`.
