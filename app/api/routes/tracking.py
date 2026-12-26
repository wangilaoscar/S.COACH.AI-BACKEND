from uuid import UUID

from fastapi import APIRouter, HTTPException, Query

from app.schemas.tracking import (
    TrackingPointCreate,
    TrackingPointResponse,
)
from app.services.tracking_service import TrackingService


router = APIRouter(
    prefix="/sessions",
    tags=["Tracking"]
)

service = TrackingService()


@router.post(
    "/{session_id}/tracking",
    response_model=TrackingPointResponse,
    status_code=201
)
def add_tracking_point(
    session_id: UUID,
    point: TrackingPointCreate
):
    try:
        return service.add_tracking_point(
            session_id,
            point
        )

    except ValueError as error:
        message = str(error)

        if message == "Skating session not found.":
            raise HTTPException(
                status_code=404,
                detail=message
            )

        raise HTTPException(
            status_code=409,
            detail=message
        )


@router.get(
    "/{session_id}/tracking",
    response_model=list[TrackingPointResponse]
)
def get_tracking_points(
    session_id: UUID,
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0)
):
    try:
        return service.get_tracking_points(
            session_id,
            limit=limit,
            offset=offset
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )