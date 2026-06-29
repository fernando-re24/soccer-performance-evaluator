"""SQLAlchemy ORM models.

Schema scope for the starter project (see README "Current Architecture"):

    Team 1---* Player
    Competition 1---* Season
    Competition 1---* Match
    Season 1---* Match
    Match 1---* PlayerMatchStats
    Player 1---* PlayerMatchStats

`Article` is included only to establish the pgvector foundation
(embedding column + extension) that the future research/RAG layer will
build on. It is intentionally minimal today: nothing writes to it yet.
"""

from __future__ import annotations

import datetime
import uuid

from pgvector.sqlalchemy import Vector
from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# Embedding dimension for the future article-embedding pipeline. 384 matches
# common small sentence-transformer models (e.g. all-MiniLM-L6-v2). This is
# a placeholder until the research/embeddings module is implemented.
EMBEDDING_DIM = 384


class Base(DeclarativeBase):
    pass


def _uuid_pk() -> Mapped[uuid.UUID]:
    return mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[uuid.UUID] = _uuid_pk()
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    short_name: Mapped[str | None] = mapped_column(String(20))
    country: Mapped[str | None] = mapped_column(String(60))

    players: Mapped[list[Player]] = relationship(back_populates="team")


class Player(Base):
    __tablename__ = "players"

    id: Mapped[uuid.UUID] = _uuid_pk()
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    position: Mapped[str | None] = mapped_column(String(30))
    nationality: Mapped[str | None] = mapped_column(String(60))
    date_of_birth: Mapped[datetime.date | None] = mapped_column(Date)
    team_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("teams.id"))

    team: Mapped[Team | None] = relationship(back_populates="players")
    match_stats: Mapped[list[PlayerMatchStats]] = relationship(back_populates="player")


class Competition(Base):
    __tablename__ = "competitions"

    id: Mapped[uuid.UUID] = _uuid_pk()
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)

    seasons: Mapped[list[Season]] = relationship(back_populates="competition")


class Season(Base):
    __tablename__ = "seasons"

    id: Mapped[uuid.UUID] = _uuid_pk()
    competition_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("competitions.id"), nullable=False)
    label: Mapped[str] = mapped_column(String(20), nullable=False)  # e.g. "2023/2024"
    start_date: Mapped[datetime.date | None] = mapped_column(Date)
    end_date: Mapped[datetime.date | None] = mapped_column(Date)

    competition: Mapped[Competition] = relationship(back_populates="seasons")
    matches: Mapped[list[Match]] = relationship(back_populates="season")

    __table_args__ = (UniqueConstraint("competition_id", "label", name="uq_season_competition_label"),)


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[uuid.UUID] = _uuid_pk()
    competition_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("competitions.id"), nullable=False)
    season_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("seasons.id"), nullable=False)
    home_team_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("teams.id"), nullable=False)
    away_team_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("teams.id"), nullable=False)
    matchday: Mapped[int | None] = mapped_column()
    kickoff_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    home_score: Mapped[int | None] = mapped_column()
    away_score: Mapped[int | None] = mapped_column()

    competition: Mapped[Competition] = relationship()
    season: Mapped[Season] = relationship(back_populates="matches")
    home_team: Mapped[Team] = relationship(foreign_keys=[home_team_id])
    away_team: Mapped[Team] = relationship(foreign_keys=[away_team_id])
    player_stats: Mapped[list[PlayerMatchStats]] = relationship(back_populates="match")


class PlayerMatchStats(Base):
    """Deterministic, per-player, per-match statistics.

    This is the ground truth the analytics layer computes against — the LLM
    never invents these numbers, it only reads them via tools.
    """

    __tablename__ = "player_match_stats"

    id: Mapped[uuid.UUID] = _uuid_pk()
    match_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("matches.id"), nullable=False)
    player_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("players.id"), nullable=False)
    team_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("teams.id"), nullable=False)

    minutes_played: Mapped[int] = mapped_column(default=0)
    goals: Mapped[int] = mapped_column(default=0)
    assists: Mapped[int] = mapped_column(default=0)
    shots: Mapped[int] = mapped_column(default=0)
    shots_on_target: Mapped[int] = mapped_column(default=0)
    expected_goals: Mapped[float] = mapped_column(Numeric(4, 2), default=0)
    passes_completed: Mapped[int] = mapped_column(default=0)
    pass_accuracy: Mapped[float | None] = mapped_column(Numeric(5, 2))
    tackles: Mapped[int] = mapped_column(default=0)
    rating: Mapped[float | None] = mapped_column(Numeric(3, 1))

    match: Mapped[Match] = relationship(back_populates="player_stats")
    player: Mapped[Player] = relationship(back_populates="match_stats")
    team: Mapped[Team] = relationship()

    __table_args__ = (UniqueConstraint("match_id", "player_id", name="uq_stats_match_player"),)


class Article(Base):
    """Foundation for the future research/RAG layer.

    Nothing populates this table yet — `app/research/*` are stubs. It exists
    now so the pgvector extension, embedding column, and migration story are
    established from day one instead of being retrofitted later.
    """

    __tablename__ = "articles"

    id: Mapped[uuid.UUID] = _uuid_pk()
    player_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("players.id"))
    match_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("matches.id"))
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False, unique=True)
    source: Mapped[str | None] = mapped_column(String(120))
    content: Mapped[str | None] = mapped_column(Text)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(EMBEDDING_DIM))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
