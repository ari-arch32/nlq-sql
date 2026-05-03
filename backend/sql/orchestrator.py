from pathlib import Path
from typing import Mapping, Sequence

from backend.core.settings import get_settings
from backend.ingestion.repository import SchemaRepository
from backend.model import AnthropicModelClient, MissingModelCredentialsError, ModelClient, ModelClientError
from backend.response.formatter import AnswerInference
from backend.sql.executor import SQLiteExecutor
from backend.sql.tools import SQLQueryCreationTool, SQLQueryValidationTool


class QueryOrchestrator:
    def __init__(
        self,
        database_path: Path,
        schema_repository: SchemaRepository | None = None,
        model_client: ModelClient | None = None,
    ) -> None:
        self.database_path = database_path
        self.schema_repository = schema_repository or SchemaRepository(database_path)
        self.model_client = model_client or AnthropicModelClient(get_settings())
        self.creation_tool = SQLQueryCreationTool(self.model_client)
        self.validation_tool = SQLQueryValidationTool(self.model_client)
        self.executor = SQLiteExecutor(database_path)
        self.answer_inference = AnswerInference(self.model_client)

    def answer(
        self,
        message: str,
        conversation_history: Sequence[Mapping[str, str]] | None = None,
    ) -> str:
        tables = self.schema_repository.list_tables()
        if not tables:
            return "No uploaded data is available yet."

        try:
            generated_sql = self.creation_tool.create(message, tables, conversation_history)
            validation = self.validation_tool.validate(generated_sql, tables, message, conversation_history)
        except MissingModelCredentialsError:
            return "Model credentials are not configured, so the question could not be answered."
        except ModelClientError:
            return "The model request failed, so the question could not be answered."

        if validation.sql is None:
            return "The query could not be validated against the uploaded data."

        try:
            rows = self.executor.execute(validation.sql)
        except Exception:
            return "The query could not be executed against the uploaded data."

        try:
            return self.answer_inference.infer(message, validation.sql, rows, conversation_history)
        except MissingModelCredentialsError:
            return "Model credentials are not configured, so the question could not be answered."
        except ModelClientError:
            return "The model request failed, so the question could not be answered."
