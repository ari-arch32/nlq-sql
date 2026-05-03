from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.core.settings import get_settings
from backend.model import AnthropicModelClient
from backend.sql.orchestrator import QueryOrchestrator

router = APIRouter(tags=["chat"])


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    text: str = Field(min_length=1)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    history: list[ChatTurn] = Field(default_factory=list, max_length=12)


class ChatResponse(BaseModel):
    response: str


@router.post("/message", response_model=ChatResponse)
async def post_message(request: ChatRequest) -> ChatResponse:
    settings = get_settings()
    answer = QueryOrchestrator(
        settings.database_path,
        model_client=AnthropicModelClient(settings),
    ).answer(
        request.message,
        conversation_history=[turn.model_dump() for turn in request.history],
    )
    return ChatResponse(response=answer)
