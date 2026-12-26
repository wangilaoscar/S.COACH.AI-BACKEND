
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TrackingPointCreate(BaseModel):

    latitude: float = Field(ge=-90, le=90)

    longitude: float = Field(ge=-180, le=180)

    recorded_at: datetime

    speed_mps: float | None = Field(
        default=None,
        ge=0
    )

    accuracy_m: float | None = Field(
        default=None,
        ge=0
    )

    @field_validator("recorded_at")
    @classmethod
    def validate_recorded_at(cls, value: datetime):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "Timestamp must include timezone information."
            )

        return value


class TrackingPointResponse(TrackingPointCreate):

    model_config = ConfigDict(from_attributes=True)

    point_id: int

    session_id: UUID
