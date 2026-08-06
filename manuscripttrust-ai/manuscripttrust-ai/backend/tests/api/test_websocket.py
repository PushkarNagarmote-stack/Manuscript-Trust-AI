"""WebSocket tests for real-time job progress (TICKET-022).

Uses FastAPI TestClient's websocket_connect to verify the /ws/jobs/{job_id}
endpoint returns a current-status snapshot on connect and streams events.
"""

from __future__ import annotations

from app.models import AnalysisJob, Project, User


def _ensure_project_and_user(db, project_id=30):
    user = db.query(User).filter(User.email == "tester@example.com").first()
    if not user:
        from app.auth import hash_password
        user = User(
            email="tester@example.com",
            password_hash=hash_password("password123"),
            role="editor",
        )
        db.add(user)
        db.commit()
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        project = Project(id=project_id, title="WS Project", owner_id=user.id)
        db.add(project)
        db.commit()
    return project


def _create_job(db, project_id):
    job = AnalysisJob(
        project_id=project_id,
        job_type="full_analysis",
        status="queued",
        progress=0,
        stage="queued",
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def test_websocket_connect_returns_current_state(client, auth_headers, db):
    _ensure_project_and_user(db)
    job = _create_job(db, 30)
    with client.websocket_connect(f"/api/ws/jobs/{job.id}") as socket:
        data = socket.receive_json()
        assert data["status"] == "queued"
        assert "progress" in data
        assert "stage" in data


def test_websocket_reconnect_gets_current_state(client, auth_headers, db):
    _ensure_project_and_user(db)
    job = _create_job(db, 30)
    job.status = "running"
    job.progress = 40
    job.stage = "compare"
    db.commit()

    with client.websocket_connect(f"/api/ws/jobs/{job.id}") as socket:
        data = socket.receive_json()
        assert data["status"] == "running"
        assert data["progress"] == 40
        assert data["stage"] == "compare"


def test_websocket_streams_job_progress(client, auth_headers, db):
    _ensure_project_and_user(db)
    job = _create_job(db, 30)
    url = f"/api/ws/jobs/{job.id}"
    with client.websocket_connect(url) as socket:
        first = socket.receive_json()
        assert first["status"] == "queued"

        # Simulate progress by updating the job and ws manager.
        from ws.job_progress import build_status_message
        from ws.job_progress import manager as ws_manager
        job.status = "running"
        job.progress = 20
        job.stage = "parse"
        db.commit()
        ws_manager.notify(
            job.id,
            build_status_message(
                job.id, "running", "parse", 20,
            ),
        )
        evt = socket.receive_json()
        assert evt["progress"] == 20
        assert evt["stage"] == "parse"
