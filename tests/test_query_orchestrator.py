from pathlib import Path

from backend.ingestion.models import FieldMetadata, TableMetadata
from backend.ingestion.service import ExcelIngestionService
from backend.model import FakeModelClient, ModelClientError
from backend.sql.orchestrator import QueryOrchestrator


def test_orchestrator_executes_valid_generated_sql(tmp_path: Path):
    database_path = _ingest_sales(tmp_path)
    model_client = FakeModelClient(
        [
            'SELECT "region", "amount" FROM "sales_sales" ORDER BY "region"',
            '{"is_validated": true, "reason": null, "fix_sql_query": null}',
            "North and South revenue rows were returned.",
        ]
    )

    answer = QueryOrchestrator(database_path, model_client=model_client).answer("show revenue by region")

    assert answer == "North and South revenue rows were returned."


def test_orchestrator_executes_repaired_sql(tmp_path: Path):
    database_path = _ingest_sales(tmp_path)
    model_client = FakeModelClient(
        [
            'SELECT "region" FROM "missing"',
            (
                '{"is_validated": false, '
                '"reason": "Unknown table name.", '
                '"fix_sql_query": "SELECT \\"region\\" FROM \\"sales_sales\\" ORDER BY \\"region\\""}'
            ),
            "The matching regions are North and South.",
        ]
    )

    answer = QueryOrchestrator(database_path, model_client=model_client).answer("show regions")

    assert answer == "The matching regions are North and South."


def test_orchestrator_rejects_invalid_failed_repair(tmp_path: Path):
    database_path = _ingest_sales(tmp_path)
    model_client = FakeModelClient(
        [
            'SELECT "region" FROM "missing"',
            (
                '{"is_validated": false, '
                '"reason": "Unknown table name.", '
                '"fix_sql_query": "DROP TABLE sales_sales"}'
            ),
        ]
    )

    answer = QueryOrchestrator(database_path, model_client=model_client).answer("show regions")

    assert answer == "The query could not be validated against the uploaded data."


def test_orchestrator_handles_execution_failure(tmp_path: Path):
    database_path = _ingest_sales(tmp_path)
    model_client = FakeModelClient(
        [
            'SELECT "region" FROM "sales_sales"',
            '{"is_validated": true, "reason": null, "fix_sql_query": null}',
        ]
    )
    database_path.unlink()
    schema_repository = _SchemaRepositoryDouble([_sales_table()])

    answer = QueryOrchestrator(
        database_path,
        schema_repository=schema_repository,
        model_client=model_client,
    ).answer("show regions")

    assert answer == "The query could not be executed against the uploaded data."


def test_orchestrator_returns_no_row_response_without_inference_call(tmp_path: Path):
    database_path = _ingest_sales(tmp_path)
    model_client = FakeModelClient(
        [
            'SELECT "region" FROM "sales_sales" WHERE "region" = \'No match\'',
            '{"is_validated": true, "reason": null, "fix_sql_query": null}',
        ]
    )

    answer = QueryOrchestrator(database_path, model_client=model_client).answer("show missing regions")

    assert answer == "No matching data was found."


def test_orchestrator_handles_model_failure(tmp_path: Path):
    database_path = _ingest_sales(tmp_path)

    class FailingModelClient:
        def complete(self, system_prompt: str, user_message: str) -> str:
            raise ModelClientError("boom")

    answer = QueryOrchestrator(database_path, model_client=FailingModelClient()).answer("show regions")

    assert answer == "The model request failed, so the question could not be answered."


def _ingest_sales(tmp_path: Path) -> Path:
    database_path = tmp_path / "generated.sqlite3"
    ExcelIngestionService(database_path).ingest([Path("tests/fixtures/sales.xlsx")])
    return database_path


def _sales_table() -> TableMetadata:
    return TableMetadata(
        source_workbook="sales.xlsx",
        source_sheet="Sales",
        table_name="sales_sales",
        fields=[
            FieldMetadata(source_name="Region", column_name="region", data_type="TEXT"),
            FieldMetadata(source_name="Amount", column_name="amount", data_type="TEXT"),
        ],
        row_count=2,
    )


class _SchemaRepositoryDouble:
    def __init__(self, tables: list[TableMetadata]) -> None:
        self.tables = tables

    def list_tables(self) -> list[TableMetadata]:
        return self.tables
