"""Analytics tools.

Thin wrappers around `app.analytics.performance` that shape the output as
Pydantic schemas, matching the tool contract described in
`app/tools/database.py`.
"""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from app.analytics import performance
from app.schemas.statistics import MetricComparison, PerformanceComparison


def get_player_average(db: Session, player_id: uuid.UUID) -> dict[str, float]:
    """Return a player's season-average value for each tracked metric."""
    return performance.get_player_average(db, player_id)


def compare_player_performance(
    db: Session, player_id: uuid.UUID, match_id: uuid.UUID
) -> PerformanceComparison:
    """Compare a player's performance in one match against their season average."""
    raw = performance.compare_to_average(db, player_id, match_id)
    return PerformanceComparison(
        player_id=player_id,
        match_id=match_id,
        metrics={label: MetricComparison(**values) for label, values in raw.items()},
    )
