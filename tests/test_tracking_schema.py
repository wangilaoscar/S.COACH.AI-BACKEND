
from datetime import datetime, timezone
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas.tracking import (
    TrackingPointCreate,
    TrackingPointResponse,
)


def test_valid_tracking_point():
    point = TrackingPointCreate(
        latitude=-1.2921,
        longitude=36.8219,
        recorded_at=datetime.now(timezone.utc),
        speed_mps=5.0,
        accuracy_m=3.0
    )

    assert point.latitude == -1.2921
    assert point.longitude == 36.8219
    assert point.speed_mps == 5.0


def test_tracking_point_allows_missing_optional_values():
    point = TrackingPointCreate(
        latitude=-1.2921,
        longitude=36.8219,
        recorded_at=datetime.now(timezone.utc)
    )

    assert point.speed_mps is None
    assert point.accuracy_m is None


@pytest.mark.parametrize(
    "latitude",
    [-91, 91]
)
def test_invalid_latitude_is_rejected(latitude):
    with pytest.raises(ValidationError):
        TrackingPointCreate(
            latitude=latitude,
            longitude=36.8219,
            recorded_at=datetime.now(timezone.utc)
        )


@pytest.mark.parametrize(
    "longitude",
    [-181, 181]
)
def test_invalid_longitude_is_rejected(longitude):
    with pytest.raises(ValidationError):
        TrackingPointCreate(
            latitude=-1.2921,
            longitude=longitude,
            recorded_at=datetime.now(timezone.utc)
        )


def test_negative_speed_is_rejected():
    with pytest.raises(ValidationError):
        TrackingPointCreate(
            latitude=-1.2921,
            longitude=36.8219,
            recorded_at=datetime.now(timezone.utc),
            speed_mps=-2.0
        )


def test_negative_accuracy_is_rejected():
    with pytest.raises(ValidationError):
        TrackingPointCreate(
            latitude=-1.2921,
            longitude=36.8219,
            recorded_at=datetime.now(timezone.utc),
            accuracy_m=-1.0
        )


def test_timezone_naive_timestamp_is_rejected():
    with pytest.raises(ValidationError):
        TrackingPointCreate(
            latitude=-1.2921,
            longitude=36.8219,
            recorded_at=datetime(2026, 12, 25, 14, 30)
        )


def test_tracking_point_response():
    point = TrackingPointResponse(
        point_id=1,
        session_id=uuid4(),
        latitude=-1.2921,
        longitude=36.8219,
        recorded_at=datetime.now(timezone.utc),
        speed_mps=5.0,
        accuracy_m=3.0
    )

    assert point.point_id == 1
    assert point.session_id is not None
