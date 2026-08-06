# ManuscriptTrust AI — Backend

AI-powered Editorial Version Intelligence Platform — **Phase 1 Backend**.

Production-ready FastAPI backend implementing authentication, role-based access
control, project management, multi-format document upload, version ordering,
file validation, and immutable audit logging.

## Tech Stack

- **Python 3.12** + **FastAPI**
- **SQLAlchemy 2.0** (async) + **Alembic** migrations
- **PostgreSQL** (primary store)
- **Redis** (token blacklist, rate limiting, Celery broker)
- **Celery** (async tasks) + **Flower** (monitoring)
- **MinIO** (S3-compatible object storage)
- **Argon2** password hashing
- **JWT** access + rotating refresh tokens (OAuth2 password flow)
- **Loguru** structured logging
- **Pydantic v2** validation

## Quick Start (Docker)

```bash
cp .env.example .env
docker compose up --build
```

This starts:

| Service   | Port  | Purpose                          |
|-----------|-------|----------------------------------|
| FastAPI   | 8000  | REST API (docs at `/docs`)       |
| PostgreSQL| 5432  | Primary database                 |
| Redis     | 6379  | Cache / broker / blacklist       |
| Celery    | —     | Background task worker           |
| Celery Beat| —    | Scheduled tasks                  |
| Flower    | 5555  | Celery monitoring UI             |
| MinIO     | 9000  | S3 object storage (console 9001) |

Alembic migrations run automatically on container startup.

## Local Development

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate        # Windows
pip install -r requirements.txt

# Set up environment
cp .env.example .env

# Run migrations
alembic upgrade head

# Start the API
uvicorn app.main:app --reload

# Start a Celery worker
celery -A app.workers.celery_app.celery_app worker --loglevel=INFO
```

## Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI entry point
│   ├── api/v1/                 # Routers (auth, users, projects, uploads, audit)
│   ├── auth/                   # JWT, OAuth2 flow
│   ├── core/                   # Config, security, exceptions
│   ├── database/               # Base, session (sync + async)
│   ├── dependencies/           # Auth + RBAC dependencies
│   ├── middleware/             # Logging, rate limit, error handler
│   ├── models/                 # SQLAlchemy 2 models (15 tables)
│   ├── repositories/           # Repository pattern layer
│   ├── schemas/                # Pydantic v2 schemas
│   ├── services/               # Business logic layer
│   ├── storage/                # MinIO/S3 utilities
│   ├── utils/                  # Logging, file validation
│   ├── workers/                # Celery app + tasks
│   └── parsers/                # DOCX, PDF, EPUB, INDD, TXT parsers
├── alembic/                    # Migrations
├── tests/                      # Unit + integration tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## Implemented Tickets

### Epic 1 — Authentication & User Management
- **TICKET-001** User Registration (Argon2 hashing, duplicate prevention, profile, email verification placeholder)
- **TICKET-002** JWT Auth (OAuth2 password flow, access + rotating refresh tokens, logout, protected routes, secure cookie, Redis blacklist)
- **TICKET-003** RBAC (Admin/Editor/Reviewer/Viewer, permission decorators, role middleware, dependency injection, project-level authorization)

### Epic 2 — Project Management
- **TICKET-004** Project CRUD, archive/delete/restore, invite members, assign roles, ownership validation
- **TICKET-005** Project Dashboard API (optimized aggregated queries)

### Epic 3 — Document Upload
- **TICKET-006** Multi-format upload (DOCX, PDF, EPUB, INDD, TXT), multipart, multi-file, async, validation, checksum, S3/MinIO, metadata
- **TICKET-007** Version ordering (drag-drop persistence, ordering validation)

### Epic 11 — Security
- **TICKET-023** File validation (size, extension, MIME, magic bytes, virus scan hook, SHA256, duplicate detection, safe filenames)
- **TICKET-024** Immutable audit logging (registration, login, logout, project actions, upload/download, role change, permission failures)

## Database Schema

15 tables: `users`, `refresh_tokens`, `projects`, `project_members`, `document_versions`, `file_metadata`, `audit_logs`, `analysis_jobs`, `corrections`, `correction_timeline`, `trust_reports`, `recommendations`, `document_changes`, `candidate_comparisons` + enum types.

All use **UUID primary keys**, foreign keys, indexes, and relationships.

## Security

- Argon2id password hashing (64 MiB, 3 iterations, 4 parallel)
- JWT signed with HS256, issuer/audience validation
- Refresh token rotation + revocation
- Redis-backed token blacklist
- Rate limiting per IP + route
- Strict file validation (size, extension, MIME, magic bytes, ClamAV hook)
- Safe filename generation, SHA-256 duplicate detection
- Immutable audit trail

## Testing

```bash
pytest -v --cov=app --cov-report=term-missing
```

## CI/CD

GitHub Actions workflow (`.github/workflows/backend.yml`) runs **Black**, **isort**,
**Ruff**, **Pytest**, and builds the Docker image on every push/PR.
