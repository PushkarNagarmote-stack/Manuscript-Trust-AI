# ManuscriptTrust AI — Member D Implementation TODO

## Goal
Build a complete, self-contained ManuscriptTrust AI backend slice for Member D:
- **Epic 8 / TICKET-017** — Trust Report Generator (ReportLab PDF)
- **Epic 10 / TICKET-021** — Async AI Jobs (Celery + in-process fallback)
- **Epic 10 / TICKET-022** — Real-time Progress Updates (polling + WebSocket)
- **Epic 6 / TICKET-014** — Correction Timeline (backend aggregation)
- **Epic 12 / TICKET-025** — PDF Download endpoint
- **Epic 13 / TICKET-026** — QA tests (unit/integration/API/E2E, >=80% backend coverage)

## Steps

### 0. Planning
- [x] Analyze existing scaffold (models, schemas, auth, celery_app, conf)
- [x] Confirm plan with user

### 1. Config & packaging
- [x] TODO.md
- [x] requirements.txt (add pytest-asyncio, pytest-dotenv)
- [x] .env.example
- [x] README.md
- [x] ASSUMPTIONS.md
- [x] docker-compose.yml
- [x] .github/workflows/ci.yml
- [x] Dockerfile

### 2. AI engine stubs (Member B stand-in)
- [x] ai_engine/comparison.py
- [x] ai_engine/correction_matching.py
- [x] ai_engine/recommendation.py
- [x] ai_engine/data_generator.py (mock contracts)

### 3. Services
- [x] services/__init__.py
- [x] services/trust_report.py (TICKET-017 ReportLab PDF)
- [x] services/job_runner.py (TICKET-021 in-process + Celery)
- [x] services/timeline_aggregator.py (TICKET-014)
- [x] services/job_progress.py (progress % mapping)

### 4. WebSocket
- [x] ws/__init__.py
- [x] ws/job_progress.py (connection manager, reconnect state)

### 5. Routers
- [x] routers/__init__.py
- [x] routers/auth.py
- [x] routers/jobs.py (TICKET-021/022)
- [x] routers/reports.py (TICKET-017/025)
- [x] routers/timeline.py (TICKET-014)

### 6. App wiring
- [x] tasks.py (Celery chain/chord)
- [x] seed_data.py
- [x] main.py (FastAPI app, router mounting, WS route)

### 7. QA / Tests (TICKET-026)
- [x] tests/__init__.py
- [x] tests/conftest.py
- [x] tests/unit/test_comparison.py
- [x] tests/unit/test_correction_matching.py
- [x] tests/unit/test_timeline_aggregator.py
- [x] tests/unit/test_trust_report.py
- [x] tests/unit/test_progress.py
- [x] tests/integration/test_job_runner.py
- [x] tests/integration/test_celery_chain.py
- [x] tests/api/test_api_reports.py
- [x] tests/api/test_api_jobs.py
- [x] tests/api/test_api_timeline.py
- [x] tests/api/test_websocket.py
- [x] tests/e2e/test_e2e_flow.py
- [x] pytest.ini / coverage config

### 8. Validation
- [x] Run pytest suite
- [x] Measure coverage (>=80%)
- [x] Verify FastAPI app boots & endpoints respond
- [x] Zip project

## Progress Legend
- [x] done
- [ ] pending
