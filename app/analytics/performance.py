"""Deterministic player-performance calculations.

Architectural rule: the LLM never computes statistics. Every number an agent
or API response surfaces is produced here (plain Python over data pulled
from Postgres), and the LLM's job is limited to interpreting/explaining
numbers it is handed via tools.
"""

from __future__ import annotations

import statistics
import uuid

from sqlalchemy.orm import Session

from app.database import repositories
from app.database.models import Match, PlayerMatchStats

# Metrics compared between a single match and a player's season average.
# Keyed by the label used in API responses -> the PlayerMatchStats attribute.
_COMPARISON_METRICS: dict[str, str] = {
    "goals": "goals",
    "assists": "assists",
    "xg": "expected_goals",
    "shots_on_target": "shots_on_target",
}


def get_last_match(db: Session, player_id: uuid.UUID) -> Match | None:
    """Return the most recent match the player has recorded stats for."""
    return repositories.get_last_match_for_player(db, player_id)


def get_player_average(db: Session, player_id: uuid.UUID) -> dict[str, float]:
    """Average each tracked metric across every match on record for the player.

    Raises ValueError if the player has no recorded stats, since an average
    of zero matches is not a meaningful number to hand to an agent.
    """
    stats_rows = repositories.list_player_match_stats(db, player_id)
    if not stats_rows:
        raise ValueError(f"No recorded match stats for player {player_id}")

    return {
        label: round(statistics.mean(float(getattr(row, attr)) for row in stats_rows), 2)
        for label, attr in _COMPARISON_METRICS.items()
    }


def compare_to_average(
    db: Session, player_id: uuid.UUID, match_id: uuid.UUID
) -> dict[str, dict[str, float]]:
    """Compare one match's stats against the player's season average.

    Returns e.g.::

        {
            "goals": {"match": 2, "average": 0.5, "delta": 1.5},
            "xg": {"match": 1.3, "average": 0.6, "delta": 0.7},
        }
    """
    match_stats = repositories.get_player_match_stats(db, player_id, match_id)
    if match_stats is None:
        raise ValueError(f"No stats found for player {player_id} in match {match_id}")

    averages = get_player_average(db, player_id)

    comparison: dict[str, dict[str, float]] = {}
    for label, attr in _COMPARISON_METRICS.items():
        match_value = round(float(getattr(match_stats, attr)), 2)
        average_value = averages[label]
        comparison[label] = {
            "match": match_value,
            "average": average_value,
            "delta": round(match_value - average_value, 2),
        }
    return comparison
