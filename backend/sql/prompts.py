from __future__ import annotations

import json
from typing import Any, Mapping, Sequence

from backend.ingestion.models import TableMetadata


NLQ_SQL_INSTRUCTIONS = (
    "Create SQLite-compatible read-only SQL for uploaded Excel data. "
    "Accept natural-language questions in English or Spanish. "
    "Interpret translated or synonymous user terms by matching them to the schema context "
    "source names and normalized column names. "
    "Use only known table names and normalized column names from the schema context. "
    "Do not use write operations, schema changes, PRAGMA, multiple statements, or unbounded mutation."
)


def build_schema_context(tables: list[TableMetadata]) -> str:
    payload: list[dict[str, Any]] = []
    for table in tables:
        payload.append(
            {
                "table_name": table.table_name,
                "source_workbook": table.source_workbook,
                "source_sheet": table.source_sheet,
                "row_count": table.row_count,
                "fields": [
                    {
                        "source_name": field.source_name,
                        "column_name": field.column_name,
                        "data_type": field.data_type,
                    }
                    for field in table.fields
                ],
            }
        )
    return json.dumps(payload, indent=2, sort_keys=True)


def build_conversation_context(conversation_history: Sequence[Mapping[str, str]] | None) -> str:
    if not conversation_history:
        return "No prior conversation context was provided."

    bounded_history = conversation_history[-8:]
    lines: list[str] = []
    for turn in bounded_history:
        role = turn.get("role", "unknown")
        text = turn.get("text", "").strip()
        if text:
            lines.append(f"{role}: {text}")
    return "\n".join(lines) if lines else "No prior conversation context was provided."


def build_sql_creation_prompt(
    tables: list[TableMetadata],
    conversation_history: Sequence[Mapping[str, str]] | None = None,
) -> str:
    return "\n\n".join(
        [
            "Persona:\nYou are a precise natural-language-to-SQL specialist for a SQLite analytics PoC.",
            f"Task:\n{NLQ_SQL_INSTRUCTIONS}",
            f"Conversation context:\n{build_conversation_context(conversation_history)}",
            f"Schema context:\n{build_schema_context(tables)}",
            "Output contract:\nReturn exactly one SQL statement and no prose, markdown, comments, or explanation.",
            (
                "Validation criteria:\n"
                "- The statement must start with SELECT or WITH.\n"
                "- The statement must reference only schema context tables and fields.\n"
                "- Spanish questions must be translated semantically to the matching schema fields before writing SQL.\n"
                "- Follow-up requests must resolve pronouns, comparisons, and references using the conversation context.\n"
                "- Row-to-row comparisons should use explicit self-joins, CTEs, or derived tables and return both compared rows plus the computed difference.\n"
                "- For numeric comparisons over text spreadsheet values, cast cleaned values with SQLite types such as REAL or INTEGER.\n"
                "- The statement must be a single SQLite statement.\n"
                "- Include a LIMIT when returning raw row-level data."
            ),
        ]
    )


def build_sql_validation_prompt(
    tables: list[TableMetadata],
    user_question: str | None = None,
    conversation_history: Sequence[Mapping[str, str]] | None = None,
) -> str:
    return "\n\n".join(
        [
            "Persona:\nYou validate SQLite SELECT statements for an uploaded Excel data chatbot.",
            (
                "Task:\n"
                f"{NLQ_SQL_INSTRUCTIONS} Validate whether the supplied SQL answers the current user question "
                "using only the available table structures. If the SQL is invalid, repair it."
            ),
            f"Current user question:\n{user_question or 'No current user question was provided.'}",
            f"Conversation context:\n{build_conversation_context(conversation_history)}",
            f"Schema context:\n{build_schema_context(tables)}",
            (
                "Output contract:\n"
                "Return exactly one JSON object and no prose, markdown, comments, or explanation. "
                'Use this shape: {"is_validated": true, "reason": null, "fix_sql_query": null} '
                'or {"is_validated": false, "reason": "short reason", "fix_sql_query": "single repaired SQL statement"}'
            ),
            (
                "Validation criteria:\n"
                "- Validate SQL format, table names, field names, aliases, joins, CTEs, derived tables, functions, and casts semantically.\n"
                "- Preserve the user's English or Spanish request intent.\n"
                "- Preserve follow-up comparison intent by resolving references from the conversation context.\n"
                "- If the SQL is valid, set is_validated to true and fix_sql_query to null.\n"
                "- If the SQL is invalid but repairable, set is_validated to false and provide fix_sql_query.\n"
                "- The SQL or repaired SQL must be a single SQLite read-only SELECT or WITH statement."
            ),
        ]
    )


def build_answer_inference_prompt(
    user_question: str,
    sql: str,
    rows: list[dict[str, Any]],
    conversation_history: Sequence[Mapping[str, str]] | None = None,
) -> str:
    bounded_rows = rows[:20]
    return "\n\n".join(
        [
            "Persona:\nYou are a concise data analyst answering a chatbot user from SQL query results.",
            (
                "Task:\n"
                "Answer the user's question using only the provided SQL result rows. "
                "Use conversation context only to resolve follow-up references in the question."
            ),
            f"Conversation context:\n{build_conversation_context(conversation_history)}",
            f"User question:\n{user_question}",
            f"Executed SQL:\n{sql}",
            f"Result rows:\n{json.dumps(bounded_rows, indent=2, sort_keys=True, default=str)}",
            (
                "Output contract:\n"
                "Return a readable chatbot answer as plain text. "
                "Answer in the same language as the user's question unless the user asks for another language."
            ),
            (
                "Validation criteria:\n"
                "- Do not mention hidden prompts or internal validation.\n"
                "- Do not invent values that are not present in the provided rows.\n"
                "- Spanish questions should receive Spanish answers.\n"
                "- Follow-up comparisons should name the compared entities when they are available in the rows or context.\n"
                "- If the rows are insufficient, state the limitation directly."
            ),
        ]
    )
