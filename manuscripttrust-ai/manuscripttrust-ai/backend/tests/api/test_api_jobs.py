"""API tests for the jobs router (TICKET-021 / TICKET-022)."""

from __future__ import annotations

import time

from app.models import AnalysisJob, Project, User


def _ensure_project_and_user(db, project_id=10):
    user = db.query(User).filter(User.email == "tester@example.com").first()
    if not user:
        from app.auth import hash_password
        user = User(email="tester@example.com", password_hash=hash_password("password123"),
                    role="editor")
        db.add(user)
        db.commit()
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        project = Project(id=project_id, title="Jobs Project", owner_id=user.id)
        db.add(project)
        db.commit()
    return project


def test_trigger_job_returns_202(client, auth_headers, db):
    _ensure_project_and_user(db)
    resp = client.post("/api/jobs", json={"project_id": 10, "job_type": "full_analysis"},
                       headers=auth_headers)
    assert resp.status_code == 202
    body = resp.json()
    assert body["status"] == "queued"
    assert body["project_id"] == 10


def test_trigger_job_requires_auth(client, db):
    _ensure_project_and_user(db)
    resp = client.post("/api/jobs", json={"project_id": 10, "job_type": "full_analysis"})
    assert resp.status_code in (401, 403)


def test_job_status_polling(client, auth_headers, db):
    _ensure_project_and_user(db)
    resp = client.post("/api/jobs", json={"project_id": 10}, headers=auth_headers)
    job_id = resp.json()["id"]

    # Wait briefly for the in-process job to (possibly) complete.
    time.sleep(0.5)
    status_resp = client.get(f"/api/jobs/{job_id}/status", headers=auth_headers)
    assert status_resp.status_code == 200
    body = status_resp.json()
    assert "status" in body
    assert "progress" in body
    assert "stage" in body


def test_job_status_404(client, auth_headers):
    resp = client.get("/api/jobs/999999/status", headers=auth_headers)
    assert resp.status_code == 404
