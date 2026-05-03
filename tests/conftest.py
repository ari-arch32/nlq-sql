from pathlib import Path
from types import SimpleNamespace

import pytest

from backend.core.settings import get_settings


@pytest.fixture
def runtime_settings(tmp_path: Path):
    settings = SimpleNamespace(
        app_name="NLQ SQL PoC Test",
        runtime_dir=tmp_path,
        upload_dir=tmp_path / "uploads",
        database_path=tmp_path / "generated.sqlite3",
        trace_dir=tmp_path / "traces",
        prompt_trace_path=tmp_path / "traces" / "prompts.txt",
        anthropic_api_key=None,
        cors_origins=["http://testserver"],
    )
    settings.upload_dir.mkdir()
    settings.trace_dir.mkdir()
    return settings


@pytest.fixture(autouse=True)
def clear_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def anyio_backend():
    return "asyncio"
