"""E2E smoke test of the 9-step MVP flow (TICKET-026).

Steps: upload -> order versions -> upload corrections -> analyze -> dashboard
-> timeline -> compare -> download report.

When Member C's UI isn't available, this runs against the API layer only and
has skip markers + TODOs for the UI-driven steps so it doesn't block CI.
"""

from __future__ import annotations

import os
import time

os.environ.setdefault("DATABASE_URL", "sqlite:///./e2e_manuscripttrust.db")

import pytest  # noqa: E402

pytestmark = pytest.mark.e2e


def test_full_api_flow(client, db):
    """Happy-path flow through all Member D API endpoints."""
    # 1. Auth
    client.post("/api/v1/auth/register", json={"email": "e2e@example.com", "password": "password123"})
    login = client.post("/api/v1/auth/login", json={"email": "e2e@example.com", "password": "password123"})
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # 2. Project (Member A stub: create directly in DB)
    from app.models import Project, User, ManuscriptVersion
    user = db.query(User).filter(User.email == "e2e@example.com").first()
    project = Project(title="E2E Manuscript", owner_id=user.id)
    db.add(project)
    db.commit()
    db.refresh(project)
    pid = project.id

    # 3. Versions
    for i in range(4):
        db.add(ManuscriptVersion(project_id=pid, filename=f"v{i}.docx", file_type="DOCX",
                                 sequence_order=i, text_snapshot=f"text {i}"))
    db.commit()

    # 4. Analyze (TICKET-021)
    resp = client.post("/api/jobs", json={"project_id": pid}, headers=headers)
    assert resp.status_code == 202
    job_id = resp.json()["id"]

    # 5. Poll status (TICKET-022)
    time.sleep(0.5)
    status_resp = client.get(f"/api/jobs/{job_id}/status", headers=headers)
    assert status_resp.status_code == 200
    assert status_resp.json()["status"] in ("queued", "running", "completed", "failed")

    # 6. Timeline (TICKET-014)
    tl = client.get(f"/api/projects/{pid}/correction-timeline", headers=headers)
    assert tl.status_code == 200

    # 7. Generate report (TICKET-017)
    gen = client.post(f"/api/projects/{pid}/report/generate", headers=headers)
    assert gen.status_code == 200

    # 8. Download report (TICKET-025)
    dl = client.get(f"/api/projects/{pid}/report/download", headers=headers)
    assert dl.status_code == 200
    assert dl.content[:4] == b"%PDF"


def test_e2e_ui_steps_are_skeleton():
    """Placeholder for browser-driven E2E steps (upload UI, dashboard, compare viewer).

    These require Member C's Next.js frontend. Marked as a skeleton with TODOs;
    skipped in CI until the frontend is available.
    """
    pytest.skip("Requires Member C's frontend: upload UI, dashboard, compare viewer, timeline UI")
