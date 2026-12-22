from collections.abc import Iterator, Sequence
from typing import TypedDict
from openai import OpenAI
from config import Settings


class ChatMessage(TypedDict):
    role: str
    content: str


class ChatBot:
    def __init__(self, settings: Settings) -> None:
        client_kwargs: dict[str, object] = {
            "api_key": settings.api_key,
            "timeout": settings.timeout_seconds,
        }
        if settings.base_url:
            if not settings.base_url.startswith(("http://", "https://")):
                raise ValueError(
                    f"OPENAI_BASE_URL must start with http:// or https://, got: {settings.base_url!r}"
                )
            client_kwargs["base_url"] = settings.base_url

        self._client = OpenAI(**client_kwargs)
        self._model = settings.model

    def _build_payload(
        self,
        messages: Sequence[ChatMessage],
        system_prompt: str,
        max_history: int = 20,
    ) -> list[dict[str, str]]:
        recent = list(messages)[-max_history:] if max_history > 0 else list(messages)
        payload: list[dict[str, str]] = []
        if system_prompt.strip():
            payload.append({"role": "system", "content": system_prompt.strip()})
        for msg in recent:
            if msg["role"] in ("user", "assistant"):
                payload.append({"role": msg["role"], "content": msg["content"]})
        return payload

    def stream_reply(
        self,
        messages: Sequence[ChatMessage],
        system_prompt: str,
        max_history: int = 20,
    ) -> Iterator[str]:
        payload = self._build_payload(messages, system_prompt, max_history)
        stream = self._client.chat.completions.create(
            model=self._model,
            messages=payload,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content if chunk.choices else None
            if delta:
                yield delta