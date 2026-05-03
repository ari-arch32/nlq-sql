from backend.ingestion.models import TableMetadata
from backend.model import ModelClient
from backend.sql.tools import SQLQueryCreationTool


class SQLGenerator:
    """Backward-compatible boundary for model-backed SQL generation."""

    def __init__(self, model_client: ModelClient) -> None:
        self.creation_tool = SQLQueryCreationTool(model_client)

    def generate(self, user_query: str, tables: list[TableMetadata]) -> str:
        return self.creation_tool.create(user_query, tables)
