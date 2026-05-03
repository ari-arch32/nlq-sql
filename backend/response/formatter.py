from typing import Any, Mapping, Sequence

from backend.model import ModelClient
from backend.sql.prompts import build_answer_inference_prompt


class AnswerInference:
    def __init__(self, model_client: ModelClient, row_limit: int = 20) -> None:
        self.model_client = model_client
        self.row_limit = row_limit

    def infer(
        self,
        user_question: str,
        sql: str,
        rows: list[dict[str, Any]],
        conversation_history: Sequence[Mapping[str, str]] | None = None,
    ) -> str:
        if not rows:
            return "No matching data was found."

        bounded_rows = rows[: self.row_limit]
        system_prompt = build_answer_inference_prompt(user_question, sql, bounded_rows, conversation_history)
        answer = self.model_client.complete(system_prompt, user_question).strip()
        return answer or "The query ran, but no answer could be inferred from the result rows."


def format_query_response(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "No matching data was found."

    preview = rows[:5]
    columns = list(preview[0].keys())
    lines = [", ".join(columns)]
    for row in preview:
        lines.append(", ".join(str(row.get(column, "")) for column in columns))

    suffix = "" if len(rows) <= 5 else f"\nShowing 5 of {len(rows)} rows."
    return "Here are the matching results:\n" + "\n".join(lines) + suffix
