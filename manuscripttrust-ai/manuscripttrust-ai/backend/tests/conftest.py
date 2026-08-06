"""Shared pytest fixtures for the ManuscriptTrust AI test suite."""

from __future__ import annotations

import os
import sys
import tempfile

# Ensure the backend package root is importable in tests.
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# Use an in-memory / temp SQLite DB for tests.
os.environ["DATABASE_URL"] = "sqlite:///./test_manuscripttrust.db"
os.environ["REPORT_DIR"] = tempfile.mkdtemp()

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db():
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def auth_headers(client):
    """Register/login a user and return auth headers."""
    email = "tester@example.com"
    password = "password123"
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def seeded_project(client, db, auth_headers):
    """Create a project and return (project_id, headers)."""
    # Ensure a user exists for ownership.
    from app.models import User
    user = db.query(User).filter(User.email == "tester@example.com").first()
    if not user:
        from app.auth import hash_password
        user = User(email="tester@example.com", password_hash=hash_password("password123"), role="editor")
        db.add(user)
        db.commit()

    from app.models import ManuscriptVersion
    project_id = 1
    # Ensure versions exist for timeline.
    if db.query(ManuscriptVersion).count() == 0:
        for i in range(1, 5):
            db.add(ManuscriptVersion(project_id=project_id, filename=f"v{i}.docx",
                                     file_type="DOCX", sequence_order=i - 1,
                                     text_snapshot=f"Version {i} content"))
        db.commit()
    return project_id, auth_headers
