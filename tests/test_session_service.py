from datetime import datetime, timezone, timedelta
from unittest.mock import patch
import pytest

from app.schemas.session import SkatingSession, SessionStatus
from app.services.session_service import SessionService


def test_session_lifecycle():
    service = SessionService()
    session = SkatingSession()

    assert session.status == SessionStatus.CREATED

    service.start_session(session)
    assert session.status == SessionStatus.ACTIVE

    service.pause_session(session)
    assert session.status == SessionStatus.PAUSED

    service.resume_session(session)
    assert session.status == SessionStatus.ACTIVE

    service.complete_session(session)
    assert session.status == SessionStatus.COMPLETED
    assert session.ended_at is not None


def test_cannot_pause_created_session():
    service = SessionService()
    session = SkatingSession()

    with pytest.raises(ValueError):
        service.pause_session(session)


def test_cannot_resume_active_session():
    service = SessionService()
    session = SkatingSession()

    service.start_session(session)

    with pytest.raises(ValueError):
        service.resume_session(session)


def test_paused_time_is_excluded():
    service = SessionService()
    session = SkatingSession()

    start_time = datetime(2026, 12, 20, 10, 0, tzinfo=timezone.utc)

    with patch("app.services.session_service.datetime") as mock_datetime:

        mock_datetime.now.return_value = start_time
        service.start_session(session)

        mock_datetime.now.return_value = start_time + timedelta(minutes=20)
        service.pause_session(session)

        assert session.duration_seconds == 1200

        mock_datetime.now.return_value = start_time + timedelta(minutes=30)
        service.resume_session(session)

        mock_datetime.now.return_value = start_time + timedelta(minutes=50)
        service.complete_session(session)

        assert session.duration_seconds == 2400


def test_completed_session_cannot_be_resumed():
    service = SessionService()
    session = SkatingSession()

    service.start_session(session)
    service.complete_session(session)

    with pytest.raises(ValueError):
        service.resume_session(session)


def test_completed_session_cannot_be_paused():
    service = SessionService()
    session = SkatingSession()

    service.start_session(session)
    service.complete_session(session)

    with pytest.raises(ValueError):
        service.pause_session(session)


def test_session_cannot_be_completed_twice():
    service = SessionService()
    session = SkatingSession()

    service.start_session(session)
    service.complete_session(session)

    with pytest.raises(ValueError):
        service.complete_session(session)