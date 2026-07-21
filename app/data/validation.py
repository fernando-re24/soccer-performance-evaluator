"""Validation for data coming from the (future) external stats API.

Kept separate from ingestion so malformed provider payloads fail fast and
loudly, before anything is written to Postgres.
"""

from __future__ import annotations

from pydantic import BaseModel, field_validator


class PlayerMatchStatsPayload(BaseModel):
    """Expected shape of one player's stats for one match from an external
    provider, prior to being mapped onto `app.database.models.PlayerMatchStats`.
    """

    player_external_id: str
    match_external_id: str
    minutes_played: int
    goals: int
    assists: int
    shots: int
    shots_on_target: int
    expected_goals: float

    @field_validator("minutes_played")
    @classmethod
    def minutes_in_range(cls, v: int) -> int:
        if not 0 <= v <= 120:
            raise ValueError(f"minutes_played out of range: {v}")
        return v

    @field_validator("shots_on_target")
    @classmethod
    def shots_on_target_not_more_than_shots(cls, v: int, info) -> int:
        shots = info.data.get("shots")
        if shots is not None and v > shots:
            raise ValueError("shots_on_target cannot exceed shots")
        return v
