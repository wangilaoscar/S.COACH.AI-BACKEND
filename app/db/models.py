from datetime import datetime
from sqlalchemy import DateTime, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class SessionModel(Base):

    __tablename__ = "sessions"

    session_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    active_started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    duration_seconds: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False
    )

    distance_meters: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False
    )

    average_speed: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False
    )

    max_speed: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False
    )