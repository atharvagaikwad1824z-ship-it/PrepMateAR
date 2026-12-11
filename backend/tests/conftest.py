"""Test setup. Every test gets its own empty in-memory database,
so tests never touch your real prepmate.db."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.dependencies import get_db
from app.main import app


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # keep one shared in-memory connection
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    # No "with" block: the app's startup (which touches the real DB) is skipped
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


VALID_USER = {
    "email": "student@example.com",
    "password": "Passw0rd123",
    "full_name": "Test Student",
}


@pytest.fixture()
def registered_user(client):
    """Registers VALID_USER and returns the register response body."""
    response = client.post("/api/auth/register", json=VALID_USER)
    assert response.status_code == 201
    return response.json()


@pytest.fixture()
def auth_headers(registered_user):
    return {"Authorization": f"Bearer {registered_user['access_token']}"}