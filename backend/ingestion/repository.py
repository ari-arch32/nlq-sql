from __future__ import annotations

import json
from pathlib import Path

from backend.database.sqlite import get_connection
from backend.ingestion.models import FieldMetadata, TableMetadata


class SchemaRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def save_tables(self, tables: list[TableMetadata]) -> None:
        with get_connection(self.database_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS _nlq_table_metadata (
                    table_name TEXT PRIMARY KEY,
                    source_workbook TEXT NOT NULL,
                    source_sheet TEXT NOT NULL,
                    row_count INTEGER NOT NULL,
                    fields_json TEXT NOT NULL
                )
                """
            )
            for table in tables:
                connection.execute(
                    """
                    INSERT OR REPLACE INTO _nlq_table_metadata (
                        table_name, source_workbook, source_sheet, row_count, fields_json
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        table.table_name,
                        table.source_workbook,
                        table.source_sheet,
                        table.row_count,
                        json.dumps([field.model_dump() for field in table.fields]),
                    ),
                )

    def list_tables(self) -> list[TableMetadata]:
        if not self.database_path.exists():
            return []

        with get_connection(self.database_path) as connection:
            try:
                rows = connection.execute(
                    """
                    SELECT table_name, source_workbook, source_sheet, row_count, fields_json
                    FROM _nlq_table_metadata
                    ORDER BY table_name
                    """
                ).fetchall()
            except Exception:
                return []

        return [
            TableMetadata(
                table_name=row["table_name"],
                source_workbook=row["source_workbook"],
                source_sheet=row["source_sheet"],
                row_count=row["row_count"],
                fields=[FieldMetadata(**field) for field in json.loads(row["fields_json"])],
            )
            for row in rows
        ]
