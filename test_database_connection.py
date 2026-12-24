from app.db.database import Base, engine, SessionLocal
from app.db.models import SessionModel

from datetime import datetime, timezone
from uuid import uuid4


def test_database_write_and_read():

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        test_id = str(uuid4())

        session = SessionModel(
            session_id=test_id,
            status="created",
            created_at=datetime.now(timezone.utc),
            duration_seconds=0.0,
            distance_meters=0.0,
            average_speed=0.0,
            max_speed=0.0
        )

        db.add(session)
        db.commit()

        saved_session = db.get(SessionModel, test_id)

        assert saved_session is not None
        assert saved_session.session_id == test_id
        assert saved_session.status == "created"

        print("Database write and read successful!")

    finally:
        if 'test_id' in locals():
            db.query(SessionModel).filter_by(
                session_id=test_id
            ).delete()
            db.commit()

        db.close()