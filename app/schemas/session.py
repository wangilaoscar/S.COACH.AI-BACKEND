from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class SessionStatus(str, Enum):
    CREATED = "created"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"


class SkatingSession(BaseModel):
    session_id: UUID = Field(default_factory=uuid4)

    status: SessionStatus = SessionStatus.CREATED

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    started_at: datetime | None = None
    ended_at: datetime | None = None

    active_started_at: datetime | None = None

    duration_seconds: float = 0.0
    distance_meters: float = 0.0
    average_speed: float = 0.0
    max_speed: float = 0.0