from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.schemas.session import SkatingSession, SessionStatus
from app.schemas.tracking import (
    TrackingPointCreate,
    TrackingPointResponse,
)
from app.services.tracking_service import TrackingService


class FakeSessionRepository:

    def __init__(self, session=None):
        self.session = session

    def get(self, session_id):
        return self.session


class FakeTrackingRepository:

    def __init__(self):
        self.created_points = []
        self.points = []

    def create(self, session_id, point):
        response = TrackingPointResponse(
            point_id=1,
            session_id=session_id,
            latitude=point.latitude,
            longitude=point.longitude,
            recorded_at=point.recorded_at,
            speed_mps=point.speed_mps,
            accuracy_m=point.accuracy_m
        )

        self.created_points.append(response)
        return response

    def get_by_session(self, session_id, limit=100, offset=0):
        return self.points[offset:offset + limit]


def create_active_session():
    return SkatingSession(
        status=SessionStatus.ACTIVE,
        started_at=datetime.now(timezone.utc)
    )


def create_tracking_point():
    return TrackingPointCreate(
        latitude=-1.2921,
        longitude=36.8219,
        recorded_at=datetime.now(timezone.utc),
        speed_mps=5.0,
        accuracy_m=3.0
    )


def test_tracking_point_can_be_added_to_active_session():
    session_id = uuid4()
    session_repository = FakeSessionRepository(
        create_active_session()
    )
    tracking_repository = FakeTrackingRepository()

    service = TrackingService(
        session_repository,
        tracking_repository
    )

    result = service.add_tracking_point(
        session_id,
        create_tracking_point()
    )

    assert result.session_id == session_id
    assert result.latitude == -1.2921
    assert len(tracking_repository.created_points) == 1


@pytest.mark.parametrize(
    "status",
    [
        SessionStatus.CREATED,
        SessionStatus.PAUSED,
        SessionStatus.COMPLETED
    ]
)
def test_tracking_point_is_rejected_for_inactive_session(status):
    session_id = uuid4()

    session = SkatingSession(status=status)

    service = TrackingService(
        FakeSessionRepository(session),
        FakeTrackingRepository()
    )

    with pytest.raises(ValueError, match="active sessions"):
        service.add_tracking_point(
            session_id,
            create_tracking_point()
        )


def test_tracking_point_is_rejected_for_nonexistent_session():
    service = TrackingService(
        FakeSessionRepository(None),
        FakeTrackingRepository()
    )

    with pytest.raises(ValueError, match="not found"):
        service.add_tracking_point(
            uuid4(),
            create_tracking_point()
        )


def test_tracking_history_can_be_retrieved():
    session_id = uuid4()

    session_repository = FakeSessionRepository(
        create_active_session()
    )

    tracking_repository = FakeTrackingRepository()

    tracking_repository.points = [
        TrackingPointResponse(
            point_id=index,
            session_id=session_id,
            latitude=-1.2921 + index * 0.001,
            longitude=36.8219,
            recorded_at=datetime.now(timezone.utc),
            speed_mps=5.0,
            accuracy_m=3.0
        )
        for index in range(1, 4)
    ]

    service = TrackingService(
        session_repository,
        tracking_repository
    )

    results = service.get_tracking_points(session_id)

    assert len(results) == 3
    assert results[0].point_id == 1
    assert results[2].point_id == 3


def test_tracking_history_supports_pagination():
    session_id = uuid4()

    tracking_repository = FakeTrackingRepository()

    tracking_repository.points = [
        TrackingPointResponse(
            point_id=index,
            session_id=session_id,
            latitude=-1.2921,
            longitude=36.8219,
            recorded_at=datetime.now(timezone.utc),
            speed_mps=5.0,
            accuracy_m=3.0
        )
        for index in range(1, 6)
    ]

    service = TrackingService(
        FakeSessionRepository(create_active_session()),
        tracking_repository
    )

    results = service.get_tracking_points(
        session_id,
        limit=2,
        offset=1
    )

    assert len(results) == 2
    assert results[0].point_id == 2
    assert results[1].point_id == 3


def test_tracking_history_rejects_nonexistent_session():
    service = TrackingService(
        FakeSessionRepository(None),
        FakeTrackingRepository()
    )

    with pytest.raises(ValueError, match="not found"):
        service.get_tracking_points(uuid4())