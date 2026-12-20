from datetime import datetime, timezone

from app.schemas.session import SkatingSession, SessionStatus


class SessionService:

    def start_session(self, session: SkatingSession):
        if session.status != SessionStatus.CREATED:
            raise ValueError("Only created sessions can be started.")

        now = datetime.now(timezone.utc)

        session.status = SessionStatus.ACTIVE
        session.started_at = now
        session.active_started_at = now

        return session

    def pause_session(self, session: SkatingSession):
        if session.status != SessionStatus.ACTIVE:
            raise ValueError("Only active sessions can be paused.")

        now = datetime.now(timezone.utc)

        elapsed = (now - session.active_started_at).total_seconds()

        session.duration_seconds += elapsed
        session.active_started_at = None
        session.status = SessionStatus.PAUSED

        return session

    def resume_session(self, session: SkatingSession):
        if session.status != SessionStatus.PAUSED:
            raise ValueError("Only paused sessions can be resumed.")

        session.active_started_at = datetime.now(timezone.utc)
        session.status = SessionStatus.ACTIVE

        return session

    def complete_session(self, session: SkatingSession):
        if session.status not in (
            SessionStatus.ACTIVE,
            SessionStatus.PAUSED
        ):
            raise ValueError("This session cannot be completed.")

        now = datetime.now(timezone.utc)

        if session.status == SessionStatus.ACTIVE:
            elapsed = (
                now - session.active_started_at
            ).total_seconds()

            session.duration_seconds += elapsed

        session.active_started_at = None
        session.ended_at = now
        session.status = SessionStatus.COMPLETED

        return session