from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Mapping, Sequence

from backend.ingestion.models import TableMetadata
from backend.model import ModelClient, ModelClientError
from backend.sql.prompts import build_sql_creation_prompt, build_sql_validation_prompt
from backend.sql.validator import ValidationResult, validate_readonly_sql


@dataclass(frozen=True)
class QueryValidationResult:
    is_validated: bool
    sql: str | None
    reason: str | None = None
    fix_sql_query: str | None = None


class SQLQueryCreationTool:
    def __init__(self, model_client: ModelClient) -> None:
        self.model_client = model_client

    def create(
        self,
        user_query: str,
        tables: list[TableMetadata],
        conversation_history: Sequence[Mapping[str, str]] | None = None,
    ) -> str:
        system_prompt = build_sql_creation_prompt(tables, conversation_history)
        return extract_sql(self.model_client.complete(system_prompt, user_query))


class SQLQueryValidationTool:
    def __init__(self, model_client: ModelClient) -> None:
        self.model_client = model_client

    def validate(
        self,
        sql: str,
        tables: list[TableMetadata],
        user_query: str | None = None,
        conversation_history: Sequence[Mapping[str, str]] | None = None,
    ) -> QueryValidationResult:
        validation_prompt = build_sql_validation_prompt(tables, user_query, conversation_history)
        try:
            model_validation = parse_validation_response(self.model_client.complete(validation_prompt, sql))
        except (json.JSONDecodeError, ValueError) as exc:
            raise ModelClientError("Model validation response was malformed.") from exc

        candidate_sql = sql if model_validation.is_validated else model_validation.fix_sql_query
        if not candidate_sql:
            return QueryValidationResult(
                False,
                None,
                model_validation.reason or "SQL could not be validated by the model.",
                None,
            )

        safety_validation = validate_readonly_sql(candidate_sql)
        if not safety_validation.is_valid:
            return QueryValidationResult(
                False,
                None,
                safety_validation.reason,
                candidate_sql if not model_validation.is_validated else None,
            )

        if model_validation.is_validated:
            return QueryValidationResult(True, safety_validation.sql, model_validation.reason, None)

        return QueryValidationResult(
            False,
            safety_validation.sql,
            model_validation.reason,
            safety_validation.sql,
        )


def validation_to_query_result(validation: ValidationResult) -> QueryValidationResult:
    return QueryValidationResult(validation.is_valid, validation.sql, validation.reason, None)


def parse_validation_response(model_output: str) -> QueryValidationResult:
    payload = extract_json_object(model_output)
    is_validated = bool(payload.get("is_validated"))
    reason = payload.get("reason")
    fix_sql_query = payload.get("fix_sql_query")

    if reason is not None and not isinstance(reason, str):
        reason = str(reason)
    if fix_sql_query is not None and not isinstance(fix_sql_query, str):
        fix_sql_query = str(fix_sql_query)

    return QueryValidationResult(
        is_validated=is_validated,
        sql=None,
        reason=reason,
        fix_sql_query=extract_sql(fix_sql_query) if fix_sql_query else None,
    )


def extract_json_object(model_output: str) -> dict[str, object]:
    text = model_output.strip()
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, flags=re.IGNORECASE | re.DOTALL)
    if fenced:
        text = fenced.group(1).strip()
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise
        parsed = json.loads(match.group(0))
    if not isinstance(parsed, dict):
        raise ValueError("Model validation response must be a JSON object.")
    return parsed


def extract_sql(model_output: str) -> str:
    text = model_output.strip()
    fenced = re.search(r"```(?:sql)?\s*(.*?)```", text, flags=re.IGNORECASE | re.DOTALL)
    if fenced:
        text = fenced.group(1).strip()
    lines = [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("--")]
    return "\n".join(lines).strip()
