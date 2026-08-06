# ManuscriptTrust AI — Member D Backend Slice

Member D's self-contained backend implementation for **ManuscriptTrust AI**:
a system that ingests manuscript versions, detects meaningful changes, tracks
intended corrections, recommends a best final candidate, and produces a
downloadable **trust report**.

This slice covers:

| Ticket | Epic | Scope |
|--------|------|-------|
| **TICKET-017** | 8  | Trust Report Generator (ReportLab PDF) |
| **TICKET-021** | 10 | Async AI Jobs (Celery + in-process fallback) |
| **TICKET-022** | 10 | Real-time Progress Updates (WebSocket + polling) |
| **TICKET-014** | 6  | Correction Timeline (backend aggregation for Member C) |
| **TICKET-025** | 12 | PDF Download endpoint |
| **TICKET-026** | 13 | QA tests (unit/integration/API/E2E, >=80% coverage) |

---

## Tech Stack

- Python 3.11+, FastAPI
- SQLAlchemy (sync, SQLite default; Postgres via `DATABASE_URL`)
- Celery + Redis (optional — falls back to in-process job runner)
- ReportLab (PDF generation)
- WebSockets (native FastAPI) + REST polling fallback
- pytest, pytest-cov, httpx (testing)

---

## Running Locally

### Option A — Quick start (no Redis/Postgres)

```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
python -m app.seed_data        # optional: seed demo data
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`. Because no `CELERY_BROKER_URL` is set,
the app uses the **in-process job runner** (background thread) — no Redis needed.

### Option B — Full stack with Docker Compose (Redis + Celery + Postgres)

```bash
# from the backend/ directory
docker-compose up --build
```

This starts:
- `api` — FastAPI on port 8000
- `worker` — Celery worker (processes the analysis chain)
- `db` — Postgres 16
- `redis` — Redis broker/result backend

### Register / Login

```
POST /api/v1/auth/register   {"email": "a@b.com", "password": "secret"}
POST /api/v1/auth/login      {"email": "a@b.com", "password": "secret"}
```

Use the returned `access_token` as a `Bearer` token.

---

## Key Endpoints

| Method | Path | Ticket |
|--------|------|--------|
| `POST` | `/api/jobs` | 021 — trigger analysis (returns 202 + job_id) |
| `GET`  | `/api/jobs/{job_id}/status` | 022 — polling fallback |
| `WS`   | `/ws/jobs/{job_id}` | 022 — real-time progress |
| `POST` | `/api/projects/{id}/report/generate` | 017 — generate trust report |
| `GET`  | `/api/projects/{id}/report/download` | 025 — download PDF |
| `GET`  | `/api/projects/{id}/correction-timeline` | 014 — timeline summary |
| `GET`  | `/api/projects/{id}/correction-timeline/contract` | 014 — exact contract JSON |

---

## Running the Test Suite

```bash
cd backend
python -m pytest -v
python -m pytest --cov=. --cov-report=term-missing --cov-fail-under=80
```

The Celery integration test uses `task_always_eager` mode so the full chain runs
synchronously in CI without a broker.

---

## Folder Structure

```
backend/
├── app/
│   ├── main.py               # FastAPI app + router mounting
│   ├── database.py           # SQLAlchemy engine/session
│   ├── models.py             # ORM models
│   ├── schemas.py            # Pydantic schemas + stub contracts
│   ├── auth.py / dependencies.py
│   ├── celery_app.py         # Celery config (optional)
│   ├── tasks.py              # Celery chain (parse→...→report)
│   ├── seed_data.py          # demo data
│   └── routers/              # auth, jobs, reports, timeline
├── services/
│   ├── trust_report.py       # TICKET-017 PDF generator
│   ├── job_runner.py         # TICKET-021 pipeline + in-process runner
│   ├── job_progress.py       # TICKET-022 progress % mapping
│   └── timeline_aggregator.py# TICKET-014 aggregation
├── ws/job_progress.py        # WebSocket connection manager
├── ai_engine/                # Stubs for Member B (comparison, matching, recommendation)
├── tests/                    # unit / integration / api / e2e
└── .github/workflows/ci.yml  # CI
```

---

## Stubbed Contracts (integration with Members A/B/C)

Member D builds against **contracts**, not implementations. The following are
stubbed and must be swapped for real services on integration:

- **Member A**: project/version DB rows + auth middleware. `app/routers/auth.py`
  and direct DB writes stand in for Member A's auth and project APIs.
- **Member B**: `ai_engine/` provides functional stubs for parsing, comparison,
  correction matching, and recommendation. See `app/schemas.py` for the fixed
  `CorrectionMatch`, `ChangeRecord`, `RecommendationResult`, `VersionMeta`
  contract shapes.
- **Member C**: the timeline `/contract` endpoint returns the exact JSON shape
  expected by Member C's Zod schemas.

See **ASSUMPTIONS.md** for the full list of assumptions made due to missing
PRD/TAD/FSD/SAD source documents.
