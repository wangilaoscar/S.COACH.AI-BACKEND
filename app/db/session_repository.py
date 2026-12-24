
from datetime import datetime, timezone
from uuid import UUID

from app.db.database import SessionLocal
from app.db.models import SessionModel
from app.schemas.session import SkatingSession, SessionStatus


class SessionRepository:

    @staticmethod
    def _normalize_datetime(value: datetime | None):
        if value is None:
            return None

        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)

        return value.astimezone(timezone.utc)

    def _to_schema(self, db_session: SessionModel):
        return SkatingSession(
            session_id=UUID(db_session.session_id),
            status=SessionStatus(db_session.status),
            created_at=self._normalize_datetime(db_session.created_at),
            started_at=self._normalize_datetime(db_session.started_at),
            ended_at=self._normalize_datetime(db_session.ended_at),
            active_started_at=self._normalize_datetime(
                db_session.active_started_at
            ),
            duration_seconds=db_session.duration_seconds,
            distance_meters=db_session.distance_meters,
            average_speed=db_session.average_speed,
            max_speed=db_session.max_speed
        )

    def create(self, session: SkatingSession):
        db = SessionLocal()

        try:
            db_session = SessionModel(
                session_id=str(session.session_id),
                status=session.status.value,
                created_at=session.created_at,
                started_at=session.started_at,
                ended_at=session.ended_at,
                active_started_at=session.active_started_at,
                duration_seconds=session.duration_seconds,
                distance_meters=session.distance_meters,
                average_speed=session.average_speed,
                max_speed=session.max_speed
            )

            db.add(db_session)
            db.commit()
            db.refresh(db_session)

            return self._to_schema(db_session)

        finally:
            db.close()

    def get(self, session_id: UUID):
        db = SessionLocal()

        try:
            db_session = db.get(SessionModel, str(session_id))

            if db_session is None:
                return None

            return self._to_schema(db_session)

        finally:
            db.close()

    def update(self, session: SkatingSession):
        db = SessionLocal()

        try:
            db_session = db.get(
                SessionModel,
                str(session.session_id)
            )

            if db_session is None:
                return None

            db_session.status = session.status.value
            db_session.started_at = session.started_at
            db_session.ended_at = session.ended_at
            db_session.active_started_at = session.active_started_at
            db_session.duration_seconds = session.duration_seconds
            db_session.distance_meters = session.distance_meters
            db_session.average_speed = session.average_speed
            db_session.max_speed = session.max_speed

            db.commit()
            db.refresh(db_session)

            return self._to_schema(db_session)

        finally:
            db.close()
