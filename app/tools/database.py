"""Read-only database tools.

These are the functions that will eventually be exposed to the LLM as
callable tools (see `app.llm.ToolSpec`). For the starter project they are
plain Python functions the LangGraph nodes call directly; wiring them behind
actual `tools=[...]` in `OllamaClient.chat()` is future work.

Every tool returns a Pydantic schema (never an ORM object) so the output is
directly JSON-serializable for a future tool-calling response.
"""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from app.database import repositories
from app.schemas.match import MatchSchema
from app.schemas.player import PlayerSchema
from app.schemas.statistics import PlayerMatchStatsSchema


def get_player(db: Session, name: str) -> PlayerSchema | None:
    """Look up a player by (partial, case-insensitive) name."""
    player = repositories.get_player_by_name(db, name)
    return PlayerSchema.model_validate(player) if player else None


def get_last_match(db: Session, player_id: uuid.UUID) -> MatchSchema | None:
    """Return the player's most recent match."""
    match = repositories.get_last_match_for_player(db, player_id)
    return MatchSchema.model_validate(match) if match else None


def get_match_stats(db: Session, player_id: uuid.UUID, match_id: uuid.UUID) -> PlayerMatchStatsSchema | None:
    """Return a player's recorded statistics for a specific match."""
    stats = repositories.get_player_match_stats(db, player_id, match_id)
    return PlayerMatchStatsSchema.model_validate(stats) if stats else None
