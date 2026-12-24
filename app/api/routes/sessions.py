from uuid import UUID

from fastapi import APIRouter, HTTPException

from app.schemas.session import SkatingSession
from app.db.session_repository import SessionRepository
from app.services.session_service import SessionService


router = APIRouter(prefix="/sessions", tags=["Sessions"])

repository = SessionRepository()
service = SessionService()

@router.post("/", response_model=SkatingSession, status_code=201)
def create_session():
    session = SkatingSession()

    return repository.create(session)


@router.get("/{session_id}", response_model=SkatingSession)
def get_session(session_id: UUID):
    session = repository.get(session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    return session
@router.post("/{session_id}/start", response_model=SkatingSession)
def start_session(session_id: UUID):
    session = repository.get(session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    try:
        service.start_session(session)
    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    return repository.update(session)
@router.post("/{session_id}/pause", response_model=SkatingSession)
def pause_session(session_id: UUID):
    session = repository.get(session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    try:
        service.pause_session(session)
    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    return repository.update(session)
@router.post("/{session_id}/resume", response_model=SkatingSession)
def resume_session(session_id: UUID):
    session = repository.get(session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    try:
        service.resume_session(session)
    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    return repository.update(session)
@router.post("/{session_id}/complete", response_model=SkatingSession)
def complete_session(session_id: UUID):
    session = repository.get(session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    try:
        service.complete_session(session)
    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    return repository.update(session)