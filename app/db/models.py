
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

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

    # One session can contain many GPS tracking points.
    tracking_points: Mapped[list["TrackingPointModel"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan"
    )


class TrackingPointModel(Base):

    __tablename__ = "tracking_points"

    __table_args__ = (
        Index(
            "ix_tracking_points_session_recorded_at",
            "session_id",
            "recorded_at"
        ),
    )

    point_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("sessions.session_id"),
        nullable=False
    )

    latitude: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    longitude: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    speed_mps: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    accuracy_m: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    # Each tracking point belongs to one skating session.
    session: Mapped["SessionModel"] = relationship(
        back_populates="tracking_points"
    )
