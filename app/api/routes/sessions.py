from uuid import UUID

from fastapi import APIRouter, HTTPException

from app.schemas.session import SkatingSession
from app.db.session_repository import SessionRepository


router = APIRouter(prefix="/sessions", tags=["Sessions"])

repository = SessionRepository()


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