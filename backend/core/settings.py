from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "NLQ SQL PoC"
    runtime_dir: Path = Path("backend/runtime")
    upload_dir: Path = Path("backend/runtime/uploads")
    database_path: Path = Path("backend/runtime/generated.sqlite3")
    trace_dir: Path = Path("backend/runtime/traces")
    prompt_trace_path: Path = Path("backend/runtime/traces/prompts.txt")
    anthropic_api_key: str | None = Field(default=None, alias="ANTROPIC_API_KEY")
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    model_config = SettingsConfigDict(extra="ignore")

    def ensure_runtime_dirs(self) -> None:
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.trace_dir.mkdir(parents=True, exist_ok=True)
        self.prompt_trace_path.parent.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_runtime_dirs()
    return settings
