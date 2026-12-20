from uuid import UUID

from app.schemas.session import SkatingSession


class SessionRepository:

    def __init__(self):
        self.sessions: dict[UUID, SkatingSession] = {}

    def create(self, session: SkatingSession):
        self.sessions[session.session_id] = session
        return session

    def get(self, session_id: UUID):
        return self.sessions.get(session_id)

    def update(self, session: SkatingSession):
        self.sessions[session.session_id] = session
        return session