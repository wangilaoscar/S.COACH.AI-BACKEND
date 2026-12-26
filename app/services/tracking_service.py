from uuid import UUID

from app.db.session_repository import SessionRepository
from app.db.tracking_repository import TrackingRepository
from app.schemas.session import SessionStatus
from app.schemas.tracking import (
    TrackingPointCreate,
    TrackingPointResponse,
)


class TrackingService:

    def __init__(
        self,
        session_repository=None,
        tracking_repository=None
    ):
        self.session_repository = (
            session_repository or SessionRepository()
        )

        self.tracking_repository = (
            tracking_repository or TrackingRepository()
        )

    def add_tracking_point(
        self,
        session_id: UUID,
        point: TrackingPointCreate
    ) -> TrackingPointResponse:

        # Confirm that the skating session exists.
        session = self.session_repository.get(session_id)

        if session is None:
            raise ValueError("Skating session not found.")

        # GPS points are only accepted during active sessions.
        if session.status != SessionStatus.ACTIVE:
            raise ValueError(
                "Tracking points can only be added to active sessions."
            )

        # Save the validated GPS point.
        return self.tracking_repository.create(
            session_id,
            point
        )

    def get_tracking_points(
        self,
        session_id: UUID,
        limit: int = 100,
        offset: int = 0
    ) -> list[TrackingPointResponse]:

        # Confirm that the skating session exists.
        session = self.session_repository.get(session_id)

        if session is None:
            raise ValueError("Skating session not found.")

        # Retrieve the session's GPS history.
        return self.tracking_repository.get_by_session(
            session_id,
            limit=limit,
            offset=offset
        )