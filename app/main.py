"""FastAPI application entry point.

Run locally with:

    uvicorn app.main:app --reload
"""

from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(
    title="Soccer Player Performance Agent System",
    description="Local-first agent system for grounded Champions League player performance Q&A.",
    version="0.1.0",
)

app.include_router(router)
