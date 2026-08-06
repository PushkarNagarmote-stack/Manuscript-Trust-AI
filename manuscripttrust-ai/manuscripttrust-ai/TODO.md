# ManuscriptTrust AI — Member D Implementation TODO

## Goal
Build a complete, self-contained **ManuscriptTrust AI backend** implementing Member D's assigned epics/tickets:
- **Epic 8 / TICKET-017** — Trust Report Generator (ReportLab PDF)
- **Epic 10 / TICKET-021** — Async AI Jobs (Celery + in-process fallback)
- **Epic 10 / TICKET-022** — Real-time Progress Updates (polling + WebSocket)
- **Epic 6 / TICKET-014** — Correction Timeline (backend aggregation)
- **Epic 12 / TICKET-025** — PDF Download endpoint
- **Epic 13 / TICKET-026** — QA tests (unit/integration/API/E2E, ≥80% backend coverage)

## Steps

### 1. Project scaffolding & config
- [x] TODO.md
- [ ] requirements.txt
- [ ] .env.example
- [ ] README.md
- [ ] docker-compose.yml

### 2. Core app layer (`backend/app/`)
- [ ] database.py  (SQLAlchemy engine/session)
- [ ] models.py    (Project, ManuscriptVersion, Correction, CorrectionTimelineEntry, TrustReport, AnalysisJob)
- [ ] schemas.py   (Pydantic schemas incl. report, job, timeline)
- [ ] auth.py      (JWT auth + RBAC)
- [ ] dependencies.py
- [ ] celery_app.py (Celery worker config)
- [ ] seed_data.py  (demo dataset: ≥4 versions, ≥5 corrections)
- [ ] main.py       (FastAPI app, router mounting, WebSocket route)

### 3. Routers (`backend/app/routers/`)
- [ ] auth.py
- [ ] reports.py    (TICKET-017/025: generate + download PDF)
- [ ] jobs.py       (TICKET-021/022: async jobs + polling + WebSocket)
- [ ] timeline.py   (TICKET-014: correction timeline aggregation)

### 4. Services (`backend/services/`)
- [ ] trust_report.py      (ReportLab PDF generator)
- [ ] job_runner.py         (in-process background task executor)
- [ ] timeline_aggregator.py (correction timeline aggregation)

### 5. AI engine (`backend/ai_engine/`)
- [ ] comparison.py         (meaningful change detection)
- [ ] correction_matching.py (semantic/reworded matching)
- [ ] confidence.py         (confidence scoring)

### 6. QA / Tests (`backend/tests/`) — TICKET-026
- [ ] conftest.py
- [ ] test_models.py            (unit)
- [ ] test_comparison.py        (unit)
- [ ] test_correction_matching.py (unit)
- [ ] test_timeline_aggregator.py (unit/integration)
- [ ] test_trust_report.py      (unit/integration - PDF generation)
- [ ] test_api_reports.py       (API)
- [ ] test_api_jobs.py          (API + polling)
- [ ] test_api_timeline.py      (API)
- [ ] test_websocket.py         (API/WebSocket)
- [ ] test_e2e_flow.py          (E2E happy path)

### 7. Validation
- [ ] Run pytest suite
- [ ] Measure coverage (≥80%)
- [ ] Verify FastAPI app boots & endpoints respond
