"""Shapes for the (future) evidence-grounding layer.

`Evidence` is the unit the verification agent will eventually check
generated claims against. For now it is produced only from structured
statistics; the `source_type="article"` path lights up once the
research/RAG layer (`app/research/`) is implemented.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class Evidence(BaseModel):
    source_type: Literal["statistics", "article"]
    summary: str
    detail: dict | None = None
    url: str | None = None


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str
    evidence: list[Evidence] = []
