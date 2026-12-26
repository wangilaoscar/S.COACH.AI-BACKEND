from datetime import datetime, timezone
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError

from app.db.database import SessionLocal
from app.db.models import SessionModel, TrackingPointModel


def test_session_can_store_tracking_points_and_cascade_delete():
    db = SessionLocal()
    session_id = str(uuid4())

    try:
        session = SessionModel(
            session_id=session_id,
            status="active",
            created_at=datetime.now(timezone.utc),
            duration_seconds=0.0,
            distance_meters=0.0,
            average_speed=0.0,
            max_speed=0.0
        )

        point1 = TrackingPointModel(
            latitude=-1.2921,
            longitude=36.8219,
            recorded_at=datetime.now(timezone.utc),
            speed_mps=5.0,
            accuracy_m=3.0,
            session=session
        )

        point2 = TrackingPointModel(
            latitude=-1.2922,
            longitude=36.8220,
            recorded_at=datetime.now(timezone.utc),
            speed_mps=5.5,
            accuracy_m=4.0,
            session=session
        )

        db.add(session)
        db.commit()

        assert len(session.tracking_points) == 2
        assert point1.session.session_id == session_id
        assert point2.session.session_id == session_id

        point_ids = [point1.point_id, point2.point_id]

        db.delete(session)
        db.commit()

        for point_id in point_ids:
            assert db.get(TrackingPointModel, point_id) is None

    finally:
        db.rollback()
        db.close()


def test_tracking_point_rejects_nonexistent_session():
    db = SessionLocal()

    try:
        invalid_point = TrackingPointModel(
            session_id=str(uuid4()),
            latitude=-1.2921,
            longitude=36.8219,
            recorded_at=datetime.now(timezone.utc),
            speed_mps=5.0,
            accuracy_m=3.0
        )

        db.add(invalid_point)

        with pytest.raises(IntegrityError):
            db.commit()

        db.rollback()

    finally:
        db.close()
