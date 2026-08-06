# ManuscriptTrust AI — Assumptions (Member D)

Member D does not have the actual **PRD / TAD / FSD / SAD** source documents.
The following assumptions are recorded explicitly so they can be validated and
corrected once the real documents are available. Where feasible, the code is
designed so integration is a **config/schema change, not a rewrite**.

---

## 1. Tech Stack

- **Backend:** Python 3.11+, FastAPI.
- **Async jobs:** Celery + Redis, with an **in-process fallback** (background
  thread) when no broker is configured.
- **DB:** SQLAlchemy with SQLite default (dev/tests) and Postgres via
  `DATABASE_URL` (prod). *Note:* the existing scaffold uses synchronous
  SQLAlchemy; async (`asyncpg`) is deferred to Member A's integration.
- **PDF:** ReportLab.
- **Real-time:** native FastAPI WebSockets + a REST polling fallback endpoint.
- **Testing:** pytest, pytest-cov, httpx, pytest-asyncio.

## 2. Members' Contracts (stubbed)

| Member | Dependency | How it's stubbed in this slice |
|--------|-----------|--------------------------------|
| A | Auth/RBAC, Project/Version DB, storage | Minimal `auth` router + direct DB writes; ownership check via `owner_id` |
| B | Parsing, comparison, correction matching, recommendation | `ai_engine/` functional stubs returning contract-shaped objects |
| C | Consumes timeline + report endpoints | `/correction-timeline/contract` returns the exact JSON contract shape |

Contract shapes are defined in `app/schemas.py` (`CorrectionMatch`,
`ChangeRecord`, `RecommendationResult`, `VersionMeta`) and match the master
prompt's stub contracts.

## 3. Ticket-Specific Assumptions

### TICKET-017 (Trust Report)
- Report data is sourced from `ai_engine.data_generator.analyze_project` when
  real services aren't wired up. On integration, this is replaced by a DB + real
  service aggregation.
- Confidence displayed as a percentage (`0.87` -> `87%`).
- Missing recommendation renders as "Pending" — the PDF still generates.

### TICKET-021 (Async Jobs)
- "Analyze project" is a chain: `parse → compare → match → recommend → report`.
- Idempotency: `create_analysis_job` returns an existing job if one is already
  queued/running/completed for the project+type (no duplicate rows).
- When Celery is disabled, the same pipeline runs in a background thread via
  `InProcessJobRunner`.
- Job status persisted on `AnalysisJob` (job_id, project_id, status,
  current_step/stage, started_at, completed_at, error).

### TICKET-022 (Real-time Progress)
- Progress mapping: queued=0, parse=20, compare=40, match=60, recommend=80,
  report/completed=100.
- On WebSocket connect, the current persisted job state is sent immediately so a
  reconnecting client doesn't miss the current status.
- Polling endpoint returns the same state as the WebSocket snapshot.

### TICKET-014 (Correction Timeline)
- Aggregation only — matching logic belongs to Member B (TICKET-013).
- The `/contract` endpoint returns the exact proposed JSON shape from the master
  prompt, to be confirmed against Member C's Zod schema.
- A correction with zero matches has an empty timeline and `final_status =
  "not_applied"`.

### TICKET-025 (PDF Download)
- The report is stored on disk (`REPORT_DIR`) at job completion and served from
  cache; it is regenerated on demand only if the file is missing.
- Returns 404 if no completed report exists, 409 if analysis is still running,
  403 for non-members.

### TICKET-026 (QA)
- Coverage gate `--cov-fail-under=80` is wired into `ci.yml`.
- The E2E test is a **skeleton** for the UI-driven steps (upload UI, dashboard,
  compare viewer) pending Member C's frontend; it is skipped in CI when the
  frontend isn't available.

## 4. Post-MVP / Stretch (TICKET-027–030)

Not started. Proposed stretch scope (to confirm with the team lead):
- TICKET-027: Report customization / branding options.
- TICKET-028: Scheduled re-analysis.
- TICKET-029: Email notification on job completion.
- TICKET-030: Report history / versioning.

## 5. Integration Checklist

- [ ] Replace `ai_engine/` stubs with Member B's real modules.
- [ ] Replace the minimal auth router with Member A's auth/RBAC + shared dependency.
- [ ] Wire project/version creation to Member A's upload API instead of direct DB writes.
- [ ] Confirm the timeline `/contract` shape against Member C's Zod schema.
- [ ] Switch to async SQLAlchemy / Postgres in production.
