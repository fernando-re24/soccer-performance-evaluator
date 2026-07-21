"""Ingestion pipeline (stub).

Future scope: fetch -> validate -> upsert. Pulls fixtures/stats via
`app.data.api.SportsStatsClient`, validates them with
`app.data.validation`, and writes them through
`app.database.repositories`. Will be called both by `scripts/ingest_history.py`
(one-time backfill of 3 seasons) and a future scheduled job (post-matchday
updates). Not implemented in the starter project.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.data.api import SportsStatsClient


async def ingest_matchday(db: Session, client: SportsStatsClient, competition: str, season: str, matchday: int) -> int:
    """Fetch and persist one matchday's stats. Returns rows written.

    Starter-project stub: not implemented until a provider is chosen (see
    `app.data.api`). Use `scripts/seed_database.py` for local development.
    """
    raise NotImplementedError("Matchday ingestion is not implemented yet.")
