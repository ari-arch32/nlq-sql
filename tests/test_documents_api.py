from pathlib import Path

import httpx
import pytest

from backend.api.routes import documents
from backend.main import app


@pytest.mark.anyio
async def test_upload_success(monkeypatch, runtime_settings):
    monkeypatch.setattr(documents, "get_settings", lambda: runtime_settings)
    fixture = Path("tests/fixtures/sales.xlsx")

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post(
            "/api/documents",
            files={
                "files": (
                    "sales.xlsx",
                    fixture.read_bytes(),
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "completed"
    assert body["tables"][0]["table_name"] == "sales_sales"
    assert runtime_settings.database_path.exists()


@pytest.mark.anyio
async def test_upload_missing_file_rejected(monkeypatch, runtime_settings):
    monkeypatch.setattr(documents, "get_settings", lambda: runtime_settings)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post("/api/documents")

    assert response.status_code == 400
    assert "At least one Excel file is required" in response.json()["detail"]


@pytest.mark.anyio
async def test_upload_unsupported_file_rejected(monkeypatch, runtime_settings):
    monkeypatch.setattr(documents, "get_settings", lambda: runtime_settings)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post("/api/documents", files={"files": ("notes.txt", b"hello", "text/plain")})

    assert response.status_code == 400
    assert "Only Excel .xlsx files are supported" in response.json()["detail"]
