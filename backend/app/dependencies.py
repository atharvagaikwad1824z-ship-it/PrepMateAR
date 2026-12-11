from collections.abc import Generator

from sqlalchemy.orm import Session

from app.database import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """Gives each request its own database session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()