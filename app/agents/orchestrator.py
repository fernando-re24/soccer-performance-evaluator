"""Orchestrator node.

Starter-project scope: deterministically inspect the user's query to decide
whether it's asking about a specific player, and resolve that player from
the database if so. A future version should let the LLM parse intent
(including match disambiguation); today's version stays rule-based so the
graph is testable without a running Ollama instance.
"""

from __future__ import annotations

from app.agents.state import AgentState
from app.database import repositories
from app.database.connection import session_scope
from app.schemas.player import PlayerSchema


def orchestrator_node(state: AgentState) -> AgentState:
    query = state["user_query"]

    with session_scope() as db:
        players = repositories.list_players(db)
        match = next((p for p in players if p.full_name.lower() in query.lower()), None)
        if match is not None:
            state["player"] = PlayerSchema.model_validate(match)

    return state
