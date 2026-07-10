from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict


class PlayerMatchStatsSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    match_id: uuid.UUID
    player_id: uuid.UUID
    team_id: uuid.UUID
    minutes_played: int
    goals: int
    assists: int
    shots: int
    shots_on_target: int
    expected_goals: float
    passes_completed: int
    pass_accuracy: float | None = None
    tackles: int
    rating: float | None = None


class MetricComparison(BaseModel):
    """A single metric's match value vs. season average."""

    match: float
    average: float
    delta: float


class PerformanceComparison(BaseModel):
    """Output shape of `app.analytics.performance.compare_to_average`."""

    player_id: uuid.UUID
    match_id: uuid.UUID
    metrics: dict[str, MetricComparison]
