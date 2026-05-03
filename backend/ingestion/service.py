from __future__ import annotations

import sqlite3
from pathlib import Path

from backend.database.sqlite import get_connection
from backend.ingestion.errors import IngestionError
from backend.ingestion.identifiers import normalize_identifier, unique_identifier
from backend.ingestion.models import FieldMetadata, IngestionResult, TableMetadata
from backend.ingestion.repository import SchemaRepository
from backend.ingestion.xlsx import read_workbook


class ExcelIngestionService:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self.schema_repository = SchemaRepository(database_path)

    def ingest(self, workbook_paths: list[Path]) -> IngestionResult:
        try:
            tables = self._load_workbooks(workbook_paths)
            self.schema_repository.save_tables(tables)
        except IngestionError:
            raise
        except Exception as exc:
            raise IngestionError("The uploaded workbook could not be ingested.") from exc

        return IngestionResult(
            status="completed",
            tables=tables,
            message=f"Ingested {len(tables)} table(s) into the generated SQLite database.",
        )

    def _load_workbooks(self, workbook_paths: list[Path]) -> list[TableMetadata]:
        table_names = {table.table_name for table in self.schema_repository.list_tables()}
        ingested: list[TableMetadata] = []
        with get_connection(self.database_path) as connection:
            for workbook_path in workbook_paths:
                for sheet in read_workbook(workbook_path):
                    table_name = unique_identifier(
                        normalize_identifier(f"{workbook_path.stem}_{sheet.name}", "table"),
                        table_names,
                    )
                    fields, rows = _sheet_to_records(sheet.rows)
                    if not fields:
                        continue
                    _create_table(connection, table_name, fields, rows)
                    ingested.append(
                        TableMetadata(
                            source_workbook=workbook_path.name,
                            source_sheet=sheet.name,
                            table_name=table_name,
                            fields=fields,
                            row_count=len(rows),
                        )
                    )

        if not ingested:
            raise IngestionError("The uploaded workbook did not contain any tabular data.")
        return ingested


def _sheet_to_records(rows: list[list[str]]) -> tuple[list[FieldMetadata], list[list[str]]]:
    headers = [cell.strip() for cell in rows[0]] if rows else []
    used_columns: set[str] = set()
    fields: list[FieldMetadata] = []
    for index, header in enumerate(headers):
        source_name = header or f"Column {index + 1}"
        column_name = unique_identifier(normalize_identifier(source_name, f"column_{index + 1}"), used_columns)
        fields.append(FieldMetadata(source_name=source_name, column_name=column_name, data_type="TEXT"))

    records: list[list[str]] = []
    for row in rows[1:]:
        padded = row[: len(fields)] + [""] * max(0, len(fields) - len(row))
        if any(value != "" for value in padded):
            records.append(padded)

    return fields, records


def _create_table(
    connection: sqlite3.Connection,
    table_name: str,
    fields: list[FieldMetadata],
    rows: list[list[str]],
) -> None:
    quoted_table = _quote_identifier(table_name)
    columns = ", ".join(f"{_quote_identifier(field.column_name)} TEXT" for field in fields)
    connection.execute(f"DROP TABLE IF EXISTS {quoted_table}")
    connection.execute(f"CREATE TABLE {quoted_table} ({columns})")
    if rows:
        column_names = ", ".join(_quote_identifier(field.column_name) for field in fields)
        placeholders = ", ".join("?" for _ in fields)
        connection.executemany(
            f"INSERT INTO {quoted_table} ({column_names}) VALUES ({placeholders})",
            rows,
        )


def _quote_identifier(identifier: str) -> str:
    return '"' + identifier.replace('"', '""') + '"'
