from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


def get_connection(database_path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def execute_select(database_path: Path, sql: str) -> list[dict[str, Any]]:
    with get_connection(database_path) as connection:
        cursor = connection.execute(sql)
        return [dict(row) for row in cursor.fetchall()]
