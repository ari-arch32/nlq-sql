from pathlib import Path

from backend.ingestion.repository import SchemaRepository
from backend.ingestion.service import ExcelIngestionService


def test_ingestion_extracts_schema_and_rows(tmp_path):
    database_path = tmp_path / "generated.sqlite3"
    service = ExcelIngestionService(database_path)

    result = service.ingest([Path("tests/fixtures/sales.xlsx")])

    assert result.status == "completed"
    assert result.tables[0].fields[0].source_name == "Region"
    assert result.tables[0].row_count == 2
    assert SchemaRepository(database_path).list_tables()[0].table_name == "sales_sales"
