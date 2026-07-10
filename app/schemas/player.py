"""API/tool-facing representations of a player.

Kept separate from `app.database.models.Player` so the ORM model can evolve
without breaking the shape agents and API clients depend on.
"""

from __future__ import annotations

import datetime
import uuid

from pydantic import BaseModel, ConfigDict


class PlayerSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    position: str | None = None
    nationality: str | None = None
    date_of_birth: datetime.date | None = None
    team_id: uuid.UUID | None = None
