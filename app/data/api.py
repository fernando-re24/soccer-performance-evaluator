"""Sports statistics API client (stub).

Future scope: a small httpx-based client for a real Champions League stats
provider (matches, lineups, per-player box scores) used to backfill history
(`scripts/ingest_history.py`) and to update stats after each matchday. Not
implemented in the starter project - `scripts/seed_database.py` populates a
synthetic dataset instead so the rest of the system has something to query.
"""

from __future__ import annotations

from pydantic import BaseModel


class MatchdayFixture(BaseModel):
    """Shape a real provider response will eventually be normalized into."""

    external_match_id: str
    competition: str
    season: str
    matchday: int
    home_team: str
    away_team: str


class SportsStatsClient:
    """Placeholder client. No provider is wired up yet."""

    def __init__(self, base_url: str, api_key: str | None = None) -> None:
        self._base_url = base_url
        self._api_key = api_key

    async def get_matchday_fixtures(self, competition: str, season: str, matchday: int) -> list[MatchdayFixture]:
        """Fetch fixtures for a given matchday.

        Starter-project stub: not implemented until a provider is chosen.
        """
        raise NotImplementedError("No sports statistics provider is configured yet.")
