# NLQ SQL PoC

This repository contains the initial scaffold for a natural-language-to-SQL chatbot over uploaded Excel workbooks.

## Backend

Install the backend dependencies:

```bash
python -m pip install -e ".[dev]"
```

Run the FastAPI service:

```bash
uvicorn backend.main:app --reload
```

Run backend tests:

```bash
python -m pytest
```

Model-backed chat uses the Anthropic adapter from `langchain-anthropic`, which is included in the backend dependencies. Configure `ANTROPIC_API_KEY` before starting the backend if you want live Sonnet 4.6 SQL creation, SQL repair, and answer inference. Do not commit real values. Agents and validation steps must not inspect `.env` files or system/process environment variables for secret values.

Before each live model request, the backend appends the exact system prompt and user prompt to `backend/runtime/traces/prompts.txt` for prompt debugging. Runtime traces are ignored by git because they can contain uploaded workbook data and user questions.

Backend tests use fakes and explicit placeholders for model behavior, so `python -m pytest` and OpenSpec validation do not require a real API key.

## Frontend

Install the frontend dependencies:

```bash
cd frontend
npm install
```

Run the React app:

```bash
npm run dev
```

Run frontend tests or linting:

```bash
npm run test
npm run lint
```

## Runtime Data

Uploaded spreadsheets, generated SQLite databases, model traces, local virtual environments, and real environment files are ignored by git. The local SQLite database is generated under `backend/runtime/`.
