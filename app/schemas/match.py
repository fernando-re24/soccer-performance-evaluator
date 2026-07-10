from __future__ import annotations

import datetime
import uuid

from pydantic import BaseModel, ConfigDict


class MatchSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    competition_id: uuid.UUID
    season_id: uuid.UUID
    home_team_id: uuid.UUID
    away_team_id: uuid.UUID
    matchday: int | None = None
    kickoff_at: datetime.datetime
    home_score: int | None = None
    away_score: int | None = None
