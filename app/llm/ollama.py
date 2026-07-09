"""LLM abstraction with an Ollama-backed implementation.

The rest of the application (agents, API layer) should depend on the
`LLMClient` protocol and the `get_llm_client()` factory below, never on
`httpx` or Ollama's wire format directly. That is what makes it possible to
swap in a hosted provider (OpenAI, Anthropic, etc.) later: implement
`LLMClient` in a new module and change what `get_llm_client()` returns.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any, Literal, Protocol

import httpx
from pydantic import BaseModel

from app.config import get_settings


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: str
    tool_call_id: str | None = None
    name: str | None = None


class ToolSpec(BaseModel):
    """JSON-schema description of a callable tool, in OpenAI/Ollama function format."""

    name: str
    description: str
    parameters: dict[str, Any]


class ToolCall(BaseModel):
    id: str
    name: str
    arguments: dict[str, Any]


class ChatResponse(BaseModel):
    content: str
    tool_calls: list[ToolCall] = []


class LLMClient(Protocol):
    """Provider-agnostic interface the rest of the app codes against."""

    async def generate(self, prompt: str, *, system: str | None = None) -> str:
        """Plain text completion for a single prompt."""
        ...

    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        tools: list[ToolSpec] | None = None,
        response_format: dict[str, Any] | None = None,
    ) -> ChatResponse:
        """Multi-turn chat, optionally offering tools and/or a JSON schema
        (`response_format`) the model should conform to."""
        ...


class OllamaClient:
    """`LLMClient` implementation backed by a local Ollama server."""

    def __init__(self, base_url: str, model: str, timeout_seconds: float = 60.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout = timeout_seconds

    async def generate(self, prompt: str, *, system: str | None = None) -> str:
        messages = []
        if system:
            messages.append(ChatMessage(role="system", content=system))
        messages.append(ChatMessage(role="user", content=prompt))
        response = await self.chat(messages)
        return response.content

    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        tools: list[ToolSpec] | None = None,
        response_format: dict[str, Any] | None = None,
    ) -> ChatResponse:
        payload: dict[str, Any] = {
            "model": self._model,
            "messages": [m.model_dump(exclude_none=True) for m in messages],
            "stream": False,
        }
        if tools:
            payload["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.parameters,
                    },
                }
                for t in tools
            ]
        if response_format:
            payload["format"] = response_format

        async with httpx.AsyncClient(base_url=self._base_url, timeout=self._timeout) as client:
            resp = await client.post("/api/chat", json=payload)
            resp.raise_for_status()
            data = resp.json()

        message = data.get("message", {})
        tool_calls = [
            ToolCall(
                id=str(i),
                name=call["function"]["name"],
                arguments=call["function"].get("arguments", {}),
            )
            for i, call in enumerate(message.get("tool_calls", []) or [])
        ]
        return ChatResponse(content=message.get("content", ""), tool_calls=tool_calls)


@lru_cache
def get_llm_client() -> LLMClient:
    """Factory for the configured LLM provider.

    This is the single place that decides *which* provider backs the app.
    Swapping providers later means changing this function, not every call
    site.
    """
    settings = get_settings()
    return OllamaClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_request_timeout_seconds,
    )
