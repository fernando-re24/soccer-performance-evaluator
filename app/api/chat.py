"""POST /chat - the single entry point into the agent workflow."""

from __future__ import annotations

from fastapi import APIRouter

from app.agents.graph import run_agent_workflow
from app.schemas.evidence import ChatRequest, ChatResponse

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    result = await run_agent_workflow(request.message)
    return ChatResponse(answer=result["answer"], evidence=result.get("evidence", []))
