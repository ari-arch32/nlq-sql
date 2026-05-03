from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol

from backend.core.settings import Settings


DEFAULT_MODEL_NAME = "claude-sonnet-4-6"


class ModelClient(Protocol):
    def complete(self, system_prompt: str, user_message: str) -> str:
        """Return a single model completion for the supplied prompt pair."""


class ModelClientError(RuntimeError):
    pass


class MissingModelCredentialsError(ModelClientError):
    pass


@dataclass
class FakeModelClient:
    responses: list[str]

    def complete(self, system_prompt: str, user_message: str) -> str:
        if not self.responses:
            raise ModelClientError("No fake model responses are configured.")
        return self.responses.pop(0)


class AnthropicModelClient:
    def __init__(self, settings: Settings, model_name: str = DEFAULT_MODEL_NAME) -> None:
        self.api_key = settings.anthropic_api_key
        self.model_name = model_name
        self.prompt_trace_path = settings.prompt_trace_path

    def complete(self, system_prompt: str, user_message: str) -> str:
        if not self.api_key:
            raise MissingModelCredentialsError("Model API key is not configured.")

        try:
            from langchain_anthropic import ChatAnthropic
        except ImportError as exc:
            raise ModelClientError("Anthropic model dependency is not installed.") from exc

        try:
            chat = ChatAnthropic(
                model=self.model_name,
                anthropic_api_key=self.api_key,
                temperature=0,
            )
            response = chat.invoke(
                [
                    ("system", system_prompt),
                    ("human", user_message),
                ]
            )
            completion = response_content_to_text(response.content)
            append_prompt_trace(
                self.prompt_trace_path,
                self.model_name,
                system_prompt,
                user_message,
                completion,
            )
        except Exception as exc:
            raise ModelClientError("Model request failed.") from exc

        return completion


def response_content_to_text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        pieces: list[str] = []
        for item in content:
            if isinstance(item, dict) and isinstance(item.get("text"), str):
                pieces.append(item["text"])
            elif isinstance(item, str):
                pieces.append(item)
        return "\n".join(pieces)
    return str(content)


def append_prompt_trace(
    path: Path,
    model_name: str,
    system_prompt: str,
    user_message: str,
    model_response: str,
) -> None:
    timestamp = datetime.now(timezone.utc).isoformat()
    entry = "\n".join(
        [
            "=" * 80,
            f"timestamp_utc: {timestamp}",
            f"model: {model_name}",
            "",
            "[system_prompt]",
            system_prompt,
            "",
            "[user_prompt]",
            user_message,
            "",
            "[model_response]",
            model_response,
            "",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as trace_file:
        trace_file.write(entry)
