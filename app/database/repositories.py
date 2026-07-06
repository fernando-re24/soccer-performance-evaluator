"""Thin data-access layer over the ORM models.

Repositories keep raw SQLAlchemy queries out of the analytics/tools/agent
layers so those layers can stay focused on business logic. Each function
takes an explicit `Session` rather than managing its own — callers control
the transaction boundary (see `app.database.connection`).
"""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import Match, Player, PlayerMatchStats, Team


def get_player_by_id(db: Session, player_id: uuid.UUID) -> Player | None:
    return db.get(Player, player_id)


def get_player_by_name(db: Session, name: str) -> Player | None:
    """Case-insensitive exact/substring match on full name.

    Good enough for the starter project's small seeded dataset. A real
    search/disambiguation flow can replace this later.
    """
    stmt = select(Player).where(Player.full_name.ilike(f"%{name}%"))
    return db.execute(stmt).scalars().first()


def list_players(db: Session) -> list[Player]:
    return list(db.execute(select(Player)).scalars().all())


def get_match_by_id(db: Session, match_id: uuid.UUID) -> Match | None:
    return db.get(Match, match_id)


def get_last_match_for_player(db: Session, player_id: uuid.UUID) -> Match | None:
    """Most recent match (by kickoff time) the player has recorded stats for."""
    stmt = (
        select(Match)
        .join(PlayerMatchStats, PlayerMatchStats.match_id == Match.id)
        .where(PlayerMatchStats.player_id == player_id)
        .order_by(Match.kickoff_at.desc())
        .limit(1)
    )
    return db.execute(stmt).scalars().first()


def get_player_match_stats(db: Session, player_id: uuid.UUID, match_id: uuid.UUID) -> PlayerMatchStats | None:
    stmt = select(PlayerMatchStats).where(
        PlayerMatchStats.player_id == player_id,
        PlayerMatchStats.match_id == match_id,
    )
    return db.execute(stmt).scalars().first()


def list_player_match_stats(db: Session, player_id: uuid.UUID) -> list[PlayerMatchStats]:
    stmt = (
        select(PlayerMatchStats)
        .where(PlayerMatchStats.player_id == player_id)
        .join(Match, Match.id == PlayerMatchStats.match_id)
        .order_by(Match.kickoff_at.asc())
    )
    return list(db.execute(stmt).scalars().all())


def get_team_by_id(db: Session, team_id: uuid.UUID) -> Team | None:
    return db.get(Team, team_id)
