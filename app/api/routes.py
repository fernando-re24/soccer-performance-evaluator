"""Top-level API router - aggregates all sub-routers for `app.main`."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.chat import router as chat_router

router = APIRouter()
router.include_router(chat_router)


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
