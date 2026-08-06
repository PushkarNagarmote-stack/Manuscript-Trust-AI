"""API tests for the reports router (TICKET-017 / TICKET-025)."""

from __future__ import annotations

from app.models import AnalysisJob, Project, User


def _ensure_project_and_user(db, project_id=1):
    user = db.query(User).filter(User.email == "tester@example.com").first()
    if not user:
        from app.auth import hash_password
        user = User(email="tester@example.com", password_hash=hash_password("password123"),
                    role="editor")
        db.add(user)
        db.commit()
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        project = Project(id=project_id, title="API Project", owner_id=user.id)
        db.add(project)
        db.commit()
    else:
        # The seed data may have created this project under a different owner;
        # reassign ownership to the tester so the authenticated user can access it.
        if project.owner_id != user.id:
            project.owner_id = user.id
            db.commit()
    return project


def test_download_report_404_when_none(client, auth_headers, db):
    _ensure_project_and_user(db)
    resp = client.get("/api/projects/1/report/download", headers=auth_headers)
    assert resp.status_code == 404


def test_generate_report_returns_pdf_metadata(client, auth_headers, db):
    _ensure_project_and_user(db)
    resp = client.post("/api/projects/1/report/generate", headers=auth_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ready"
    assert body["bytes"] > 0


def test_download_report_after_generate(client, auth_headers, db):
    _ensure_project_and_user(db)
    client.post("/api/projects/1/report/generate", headers=auth_headers)
    resp = client.get("/api/projects/1/report/download", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert "attachment" in resp.headers.get("content-disposition", "")
    assert resp.content[:4] == b"%PDF"


def test_download_report_forbidden_for_non_member(client, db):
    _ensure_project_and_user(db)
    client.post("/api/v1/auth/register", json={"email": "other@example.com", "password": "password123"})
    login = client.post("/api/v1/auth/login", json={"email": "other@example.com", "password": "password123"})
    other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    resp = client.get("/api/projects/1/report/download", headers=other_headers)
    assert resp.status_code == 403


def test_generate_report_409_when_analysis_in_progress(client, auth_headers, db):
    _ensure_project_and_user(db)
    job = AnalysisJob(project_id=1, job_type="full_analysis", status="running",
                      progress=50, stage="compare")
    db.add(job)
    db.commit()
    resp = client.post("/api/projects/1/report/generate", headers=auth_headers)
    assert resp.status_code == 409
