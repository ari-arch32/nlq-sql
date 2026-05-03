from pathlib import Path
from typing import Any

from backend.database.sqlite import execute_select


class SQLiteExecutor:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def execute(self, sql: str) -> list[dict[str, Any]]:
        return execute_select(self.database_path, sql)
