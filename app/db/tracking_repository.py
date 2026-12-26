from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select

from app.db.database import SessionLocal
from app.db.models import TrackingPointModel
from app.schemas.tracking import (
    TrackingPointCreate,
    TrackingPointResponse,
)


class TrackingRepository:

    @staticmethod
    def _normalize_datetime(value: datetime) -> datetime:
        """Ensure timestamps returned from SQLite are UTC-aware."""
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)

        return value.astimezone(timezone.utc)

    def _to_schema(
        self,
        point: TrackingPointModel
    ) -> TrackingPointResponse:
        """Convert a database tracking point into an API response."""
        return TrackingPointResponse(
            point_id=point.point_id,
            session_id=UUID(point.session_id),
            latitude=point.latitude,
            longitude=point.longitude,
            recorded_at=self._normalize_datetime(point.recorded_at),
            speed_mps=point.speed_mps,
            accuracy_m=point.accuracy_m
        )

    def create(
        self,
        session_id: UUID,
        point: TrackingPointCreate
    ) -> TrackingPointResponse:
        """Save one GPS tracking point."""
        db = SessionLocal()

        try:
            db_point = TrackingPointModel(
                session_id=str(session_id),
                latitude=point.latitude,
                longitude=point.longitude,
                recorded_at=point.recorded_at.astimezone(timezone.utc),
                speed_mps=point.speed_mps,
                accuracy_m=point.accuracy_m
            )

            db.add(db_point)
            db.commit()
            db.refresh(db_point)

            return self._to_schema(db_point)

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    def get_by_session(
        self,
        session_id: UUID,
        limit: int = 100,
        offset: int = 0
    ) -> list[TrackingPointResponse]:
        """Retrieve a session's GPS points in chronological order."""

        if not 1 <= limit <= 1000:
            raise ValueError("Limit must be between 1 and 1000.")

        if offset < 0:
            raise ValueError("Offset cannot be negative.")

        db = SessionLocal()

        try:
            statement = (
                select(TrackingPointModel)
                .where(
                    TrackingPointModel.session_id == str(session_id)
                )
                .order_by(
                    TrackingPointModel.recorded_at.asc(),
                    TrackingPointModel.point_id.asc()
                )
                .offset(offset)
                .limit(limit)
            )

            points = db.scalars(statement).all()

            return [
                self._to_schema(point)
                for point in points
            ]

        finally:
            db.close()