
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.main import app
from app.api.routes import sessions
from app.db.database import SessionLocal
from app.db.models import SessionModel


client = TestClient(app)


@pytest.fixture
def reset_sessions():
    db = SessionLocal()

    try:
        db.execute(delete(SessionModel))
        db.commit()
    finally:
        db.close()

    yield

    db = SessionLocal()

    try:
        db.execute(delete(SessionModel))
        db.commit()
    finally:
        db.close()



def test_full_session_lifecycle(reset_sessions):

    # 1. Create session
    response = client.post("/sessions/")

    assert response.status_code == 201

    session_id = response.json()["session_id"]

    # 2. Start session
    response = client.post(
        f"/sessions/{session_id}/start"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "active"

    # 3. Pause session
    response = client.post(
        f"/sessions/{session_id}/pause"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "paused"

    # 4. Resume session
    response = client.post(
        f"/sessions/{session_id}/resume"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "active"

    # 5. Complete session
    response = client.post(
        f"/sessions/{session_id}/complete"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "completed"

    # 6. Prevent duplicate completion
    response = client.post(
        f"/sessions/{session_id}/complete"
    )

    assert response.status_code == 409


def test_get_nonexistent_session():

    fake_id = "00000000-0000-0000-0000-000000000000"

    response = client.get(f"/sessions/{fake_id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Session not found"
def test_cannot_pause_created_session():

    # Create a new session
    response = client.post("/sessions/")

    assert response.status_code == 201

    session_id = response.json()["session_id"]

    # Attempt to pause without starting
    response = client.post(
        f"/sessions/{session_id}/pause"
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Only active sessions can be paused."
    )


def test_cannot_resume_created_session():

    # Create a new session
    response = client.post("/sessions/")

    assert response.status_code == 201

    session_id = response.json()["session_id"]

    # Attempt to resume without starting or pausing
    response = client.post(
        f"/sessions/{session_id}/resume"
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Only paused sessions can be resumed."
    )   