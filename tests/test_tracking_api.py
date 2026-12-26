from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.main import app
from app.db.database import SessionLocal
from app.db.models import SessionModel, TrackingPointModel


client = TestClient(app)


@pytest.fixture
def reset_tracking_data():
    db = SessionLocal()

    try:
        db.execute(delete(TrackingPointModel))
        db.execute(delete(SessionModel))
        db.commit()
    finally:
        db.close()

    yield

    db = SessionLocal()

    try:
        db.execute(delete(TrackingPointModel))
        db.execute(delete(SessionModel))
        db.commit()
    finally:
        db.close()


def create_active_session():
    response = client.post("/sessions/")
    assert response.status_code == 201

    session_id = response.json()["session_id"]

    response = client.post(
        f"/sessions/{session_id}/start"
    )
    assert response.status_code == 200

    return session_id


def create_tracking_payload(timestamp=None):
    return {
        "latitude": -1.2921,
        "longitude": 36.8219,
        "recorded_at": (
            timestamp or datetime.now(timezone.utc)
        ).isoformat(),
        "speed_mps": 5.0,
        "accuracy_m": 3.0
    }


def test_add_tracking_point_to_active_session(reset_tracking_data):
    session_id = create_active_session()

    response = client.post(
        f"/sessions/{session_id}/tracking",
        json=create_tracking_payload()
    )

    assert response.status_code == 201

    data = response.json()

    assert data["session_id"] == session_id
    assert data["latitude"] == -1.2921
    assert data["longitude"] == 36.8219
    assert data["speed_mps"] == 5.0
    assert data["point_id"] is not None


def test_cannot_add_tracking_point_to_created_session(reset_tracking_data):
    response = client.post("/sessions/")
    session_id = response.json()["session_id"]

    response = client.post(
        f"/sessions/{session_id}/tracking",
        json=create_tracking_payload()
    )

    assert response.status_code == 409
    assert "active sessions" in response.json()["detail"]


def test_cannot_add_tracking_point_to_paused_session(reset_tracking_data):
    session_id = create_active_session()

    response = client.post(
        f"/sessions/{session_id}/pause"
    )
    assert response.status_code == 200

    response = client.post(
        f"/sessions/{session_id}/tracking",
        json=create_tracking_payload()
    )

    assert response.status_code == 409


def test_add_tracking_point_to_nonexistent_session(reset_tracking_data):
    fake_id = "00000000-0000-0000-0000-000000000000"

    response = client.post(
        f"/sessions/{fake_id}/tracking",
        json=create_tracking_payload()
    )

    assert response.status_code == 404


def test_get_tracking_history(reset_tracking_data):
    session_id = create_active_session()

    start_time = datetime.now(timezone.utc)

    for index in range(3):
        payload = create_tracking_payload(
            start_time + timedelta(seconds=index * 10)
        )

        response = client.post(
            f"/sessions/{session_id}/tracking",
            json=payload
        )

        assert response.status_code == 201

    response = client.get(
        f"/sessions/{session_id}/tracking"
    )

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_tracking_history_supports_pagination(reset_tracking_data):
    session_id = create_active_session()

    start_time = datetime.now(timezone.utc)

    for index in range(5):
        payload = create_tracking_payload(
            start_time + timedelta(seconds=index)
        )

        response = client.post(
            f"/sessions/{session_id}/tracking",
            json=payload
        )

        assert response.status_code == 201

    response = client.get(
        f"/sessions/{session_id}/tracking?limit=2&offset=1"
    )

    assert response.status_code == 200

    results = response.json()

    assert len(results) == 2
    assert results[0]["point_id"] < results[1]["point_id"]


def test_get_tracking_history_for_nonexistent_session(reset_tracking_data):
    fake_id = "00000000-0000-0000-0000-000000000000"

    response = client.get(
        f"/sessions/{fake_id}/tracking"
    )

    assert response.status_code == 404


def test_invalid_tracking_coordinates_return_422(reset_tracking_data):
    session_id = create_active_session()

    payload = create_tracking_payload()
    payload["latitude"] = 95

    response = client.post(
        f"/sessions/{session_id}/tracking",
        json=payload
    )

    assert response.status_code == 422