import httpx
import pytest

from backend.api.routes import chat
from backend.main import app


@pytest.mark.anyio
async def test_chat_message_requires_non_empty_body(monkeypatch, runtime_settings):
    monkeypatch.setattr(chat, "get_settings", lambda: runtime_settings)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post("/api/message", json={"message": ""})

    assert response.status_code == 422
    assert "message" in response.text


@pytest.mark.anyio
async def test_chat_preserves_response_contract(monkeypatch, runtime_settings):
    monkeypatch.setattr(chat, "get_settings", lambda: runtime_settings)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post(
            "/api/message",
            json={
                "message": "compare it with the second entity",
                "history": [
                    {"role": "user", "text": "which property did the first entity buy?"},
                    {"role": "assistant", "text": "The first entity bought property A."},
                ],
            },
        )

    assert response.status_code == 200
    assert isinstance(response.json()["response"], str)


@pytest.mark.anyio
async def test_chat_rejects_invalid_history_role(monkeypatch, runtime_settings):
    monkeypatch.setattr(chat, "get_settings", lambda: runtime_settings)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post(
            "/api/message",
            json={"message": "show sales", "history": [{"role": "system", "text": "hidden"}]},
        )

    assert response.status_code == 422
    assert "history" in response.text
