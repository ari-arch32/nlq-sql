import pytest

from backend.ingestion.models import FieldMetadata, TableMetadata
from backend.model import FakeModelClient, ModelClientError
from backend.sql.tools import SQLQueryValidationTool, parse_validation_response
from backend.sql.validator import validate_readonly_sql


def test_readonly_safety_gate_rejects_write_sql():
    result = validate_readonly_sql("DROP TABLE sales_sales")

    assert not result.is_valid
    assert result.reason == "Only read-only SELECT queries are allowed."


def test_readonly_safety_gate_allows_complex_select_shapes():
    sql = """
    WITH first_sale AS (
        SELECT "region", CAST(REPLACE("revenue", '$', '') AS REAL) AS "price"
        FROM "sales_sales"
        WHERE "region" = 'North'
    ),
    second_sale AS (
        SELECT "region", CAST(REPLACE("revenue", '$', '') AS REAL) AS "price"
        FROM "sales_sales"
        WHERE "region" = 'South'
    )
    SELECT
        first_sale."region" AS "first_region",
        second_sale."region" AS "second_region",
        first_sale."price" - second_sale."price" AS "price_difference"
    FROM first_sale
    CROSS JOIN second_sale
    """

    result = validate_readonly_sql(sql)

    assert result.is_valid


def test_validation_tool_accepts_model_validated_sql():
    tool = SQLQueryValidationTool(
        FakeModelClient(['{"is_validated": true, "reason": null, "fix_sql_query": null}'])
    )

    result = tool.validate('SELECT "region" FROM "sales_sales"', [_sales_table()])

    assert result.is_validated
    assert result.sql == 'SELECT "region" FROM "sales_sales"'
    assert result.fix_sql_query is None


def test_validation_tool_uses_model_repaired_sql():
    tool = SQLQueryValidationTool(
        FakeModelClient(
            [
                (
                    '{"is_validated": false, '
                    '"reason": "Unknown table name.", '
                    '"fix_sql_query": "SELECT \\"region\\" FROM \\"sales_sales\\" LIMIT 20"}'
                )
            ]
        )
    )

    result = tool.validate('SELECT "region" FROM "missing"', [_sales_table()])

    assert not result.is_validated
    assert result.sql == 'SELECT "region" FROM "sales_sales" LIMIT 20'
    assert result.fix_sql_query == 'SELECT "region" FROM "sales_sales" LIMIT 20'
    assert result.reason == "Unknown table name."


def test_validation_tool_rejects_model_repair_that_fails_safety_gate():
    tool = SQLQueryValidationTool(
        FakeModelClient(
            [
                (
                    '{"is_validated": false, '
                    '"reason": "Repair required.", '
                    '"fix_sql_query": "DROP TABLE sales_sales"}'
                )
            ]
        )
    )

    result = tool.validate('SELECT "region" FROM "missing"', [_sales_table()])

    assert not result.is_validated
    assert result.sql is None
    assert result.fix_sql_query == "DROP TABLE sales_sales"
    assert result.reason == "Only read-only SELECT queries are allowed."


def test_validation_tool_rejects_malformed_model_validation_response():
    tool = SQLQueryValidationTool(FakeModelClient(["not json"]))

    with pytest.raises(ModelClientError):
        tool.validate('SELECT "region" FROM "sales_sales"', [_sales_table()])


def test_parse_validation_response_accepts_fenced_json():
    result = parse_validation_response(
        '```json\n{"is_validated": true, "reason": null, "fix_sql_query": null}\n```'
    )

    assert result.is_validated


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
