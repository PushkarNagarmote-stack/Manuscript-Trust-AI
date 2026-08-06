"""API tests for the timeline router (TICKET-014)."""

from __future__ import annotations

from app.models import Correction, Project, User


def _ensure_project_and_user(db, project_id=20):
    user = db.query(User).filter(User.email == "tester@example.com").first()
    if not user:
        from app.auth import hash_password
        user = User(email="tester@example.com", password_hash=hash_password("password123"),
                    role="editor")
        db.add(user)
        db.commit()
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        project = Project(id=project_id, title="Timeline Project", owner_id=user.id)
        db.add(project)
        db.commit()
    return project


def test_timeline_endpoint_returns_summary(client, auth_headers, db):
    _ensure_project_and_user(db)
    corr = Correction(project_id=20, correction_text="fix this", status="not_found",
                      final_outcome="unresolved", importance="low", confidence=0.0)
    db.add(corr)
    db.commit()
    resp = client.get("/api/projects/20/correction-timeline", headers=auth_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["project_id"] == 20
    assert body["total_corrections"] >= 1
    assert "corrections" in body


def test_timeline_contract_shape(client, auth_headers, db):
    _ensure_project_and_user(db)
    if db.query(Correction).filter(Correction.project_id == 20).count() == 0:
        db.add(Correction(project_id=20, correction_text="fix", status="not_found",
                          final_outcome="unresolved", importance="low", confidence=0.0))
        db.commit()
    resp = client.get("/api/projects/20/correction-timeline/contract", headers=auth_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert "corrections" in body
    for c in body["corrections"]:
        assert "correction_id" in c
        assert "correction_text" in c
        assert "timeline" in c
        assert "final_status" in c


def test_timeline_requires_auth(client, db):
    _ensure_project_and_user(db)
    resp = client.get("/api/projects/20/correction-timeline")
    assert resp.status_code in (401, 403)
