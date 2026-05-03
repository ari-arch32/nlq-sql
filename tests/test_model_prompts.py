from pathlib import Path

from backend.ingestion.models import FieldMetadata, TableMetadata
from backend.model import FakeModelClient, append_prompt_trace
from backend.sql.prompts import (
    build_answer_inference_prompt,
    build_sql_creation_prompt,
    build_sql_validation_prompt,
)
from backend.sql.tools import SQLQueryCreationTool


def test_sql_creation_prompt_includes_schema_and_contract():
    prompt = build_sql_creation_prompt([_sales_table()])

    assert "Persona:" in prompt
    assert "Task:" in prompt
    assert "Schema context:" in prompt
    assert "Output contract:" in prompt
    assert "Validation criteria:" in prompt
    assert "sales_sales" in prompt
    assert "region" in prompt
    assert "Return exactly one SQL statement" in prompt


def test_sql_creation_prompt_supports_spanish_questions():
    prompt = build_sql_creation_prompt([_sales_table()])

    assert "English or Spanish" in prompt
    assert "translated or synonymous user terms" in prompt
    assert "Spanish questions must be translated semantically" in prompt


def test_sql_creation_prompt_includes_follow_up_conversation_context():
    prompt = build_sql_creation_prompt(
        [_sales_table()],
        [
            {"role": "user", "text": "Que inmueble compro el primer cliente?"},
            {"role": "assistant", "text": "El primer cliente compro el inmueble A."},
        ],
    )

    assert "Conversation context:" in prompt
    assert "user: Que inmueble compro el primer cliente?" in prompt
    assert "assistant: El primer cliente compro el inmueble A." in prompt
    assert "Follow-up requests must resolve pronouns, comparisons, and references" in prompt
    assert "Row-to-row comparisons should use explicit self-joins, CTEs, or derived tables" in prompt
    assert "cast cleaned values with SQLite types such as REAL or INTEGER" in prompt


def test_sql_validation_prompt_uses_model_validation_contract():
    prompt = build_sql_validation_prompt(
        [_sales_table()],
        "Comparalo con el inmueble que compro el segundo cliente",
        [{"role": "user", "text": "Que inmueble compro el primer cliente?"}],
    )

    assert "You validate SQLite SELECT statements" in prompt
    assert "Return exactly one JSON object" in prompt
    assert '"is_validated": true' in prompt
    assert "fix_sql_query" in prompt
    assert "Validate SQL format, table names, field names" in prompt
    assert "user: Que inmueble compro el primer cliente?" in prompt


def test_answer_inference_prompt_responds_in_user_language():
    prompt = build_answer_inference_prompt(
        "mostrame ventas por region",
        'SELECT "region", "revenue" FROM "sales_sales"',
        [{"region": "North", "revenue": 100}],
    )

    assert "Answer in the same language as the user's question" in prompt
    assert "Spanish questions should receive Spanish answers" in prompt


def test_answer_inference_prompt_includes_follow_up_context():
    prompt = build_answer_inference_prompt(
        "Comparalo con el inmueble que compro el segundo cliente",
        'SELECT "buyer", "property" FROM "sales_sales"',
        [{"buyer": "first", "property": "A"}, {"buyer": "second", "property": "B"}],
        [{"role": "user", "text": "Que inmueble compro el primer cliente?"}],
    )

    assert "Conversation context:" in prompt
    assert "user: Que inmueble compro el primer cliente?" in prompt
    assert "Follow-up comparisons should name the compared entities" in prompt


def test_query_creation_uses_injected_model_client():
    model_client = FakeModelClient(['SELECT "region" FROM "sales_sales" LIMIT 20'])
    tool = SQLQueryCreationTool(model_client)

    sql = tool.create("show regions", [_sales_table()])

    assert sql == 'SELECT "region" FROM "sales_sales" LIMIT 20'


def test_prompt_trace_writes_system_user_and_model_response(tmp_path: Path):
    trace_path = tmp_path / "traces" / "prompts.txt"

    append_prompt_trace(
        trace_path,
        "claude-sonnet-4-6",
        "system text",
        "user text",
        "model response text",
    )

    trace = trace_path.read_text(encoding="utf-8")
    assert "model: claude-sonnet-4-6" in trace
    assert "[system_prompt]\nsystem text" in trace
    assert "[user_prompt]\nuser text" in trace
    assert "[model_response]\nmodel response text" in trace


def _sales_table() -> TableMetadata:
    return TableMetadata(
        source_workbook="sales.xlsx",
        source_sheet="Sales",
        table_name="sales_sales",
        fields=[
            FieldMetadata(source_name="Region", column_name="region", data_type="TEXT"),
            FieldMetadata(source_name="Revenue", column_name="revenue", data_type="TEXT"),
        ],
        row_count=2,
    )
