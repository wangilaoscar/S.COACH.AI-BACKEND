from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from app.db.database import SessionLocal
from app.db.models import SessionModel
from app.db.tracking_repository import TrackingRepository
from app.schemas.tracking import TrackingPointCreate


repository = TrackingRepository()


def create_test_session(session_id):
    db = SessionLocal()

    try:
        session = SessionModel(
            session_id=str(session_id),
            status="active",
            created_at=datetime.now(timezone.utc),
            duration_seconds=0.0,
            distance_meters=0.0,
            average_speed=0.0,
            max_speed=0.0
        )

        db.add(session)
        db.commit()

    finally:
        db.close()


def delete_test_session(session_id):
    db = SessionLocal()

    try:
        session = db.get(SessionModel, str(session_id))

        if session:
            db.delete(session)
            db.commit()

    finally:
        db.close()


def test_create_tracking_point():
    session_id = uuid4()
    create_test_session(session_id)

    try:
        point = TrackingPointCreate(
            latitude=-1.2921,
            longitude=36.8219,
            recorded_at=datetime.now(timezone.utc),
            speed_mps=5.0,
            accuracy_m=3.0
        )

        saved_point = repository.create(session_id, point)

        assert saved_point.point_id is not None
        assert saved_point.session_id == session_id
        assert saved_point.latitude == -1.2921
        assert saved_point.longitude == 36.8219

    finally:
        delete_test_session(session_id)


def test_tracking_points_are_returned_chronologically():
    session_id = uuid4()
    create_test_session(session_id)

    try:
        start_time = datetime.now(timezone.utc)

        timestamps = [
            start_time + timedelta(seconds=20),
            start_time,
            start_time + timedelta(seconds=10)
        ]

        for index, timestamp in enumerate(timestamps):
            point = TrackingPointCreate(
                latitude=-1.2921 + index * 0.001,
                longitude=36.8219,
                recorded_at=timestamp,
                speed_mps=5.0,
                accuracy_m=3.0
            )

            repository.create(session_id, point)

        results = repository.get_by_session(session_id)

        assert len(results) == 3

        assert [
            point.recorded_at for point in results
        ] == sorted(
            point.recorded_at for point in results
        )

    finally:
        delete_test_session(session_id)


def test_tracking_points_support_pagination():
    session_id = uuid4()
    create_test_session(session_id)

    try:
        start_time = datetime.now(timezone.utc)

        for index in range(5):
            point = TrackingPointCreate(
                latitude=-1.2921 + index * 0.001,
                longitude=36.8219,
                recorded_at=start_time + timedelta(seconds=index),
                speed_mps=5.0,
                accuracy_m=3.0
            )

            repository.create(session_id, point)

        results = repository.get_by_session(
            session_id,
            limit=2,
            offset=1
        )

        assert len(results) == 2
        assert results[0].latitude == pytest.approx(-1.2911)
        assert results[1].latitude == pytest.approx(-1.2901)

    finally:
        delete_test_session(session_id)


def test_empty_session_returns_empty_tracking_list():
    session_id = uuid4()
    create_test_session(session_id)

    try:
        results = repository.get_by_session(session_id)

        assert results == []

    finally:
        delete_test_session(session_id)


@pytest.mark.parametrize(
    "limit, offset",
    [
        (0, 0),
        (1001, 0),
        (10, -1)
    ]
)
def test_invalid_pagination_values_are_rejected(limit, offset):
    with pytest.raises(ValueError):
        repository.get_by_session(
            uuid4(),
            limit=limit,
            offset=offset
        )