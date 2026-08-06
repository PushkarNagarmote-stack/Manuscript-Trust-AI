# ManuscriptTrust AI — Backend Build Checklist

## Foundation
- [x] Project scaffolding (backend directory structure)
- [ ] requirements.txt
- [ ] .env.example
- [ ] config/settings.py
- [ ] utils/logging.py

## Database & Models
- [ ] database/base.py, database/session.py
- [ ] models/enums.py
- [ ] models/user.py, token.py
- [ ] models/project.py, member.py
- [ ] models/document.py, change.py, file_metadata.py
- [ ] models/correction.py, correction_timeline.py
- [ ] models/comparison.py, recommendation.py, trust_report.py
- [ ] models/job.py, audit.py
- [ ] Alembic migrations

## Auth & Security
- [ ] auth/security.py (Argon2)
- [ ] auth/jwt.py
- [ ] auth/oauth2.py
- [ ] dependencies/auth.py, rbac.py
- [ ] middleware (rate limit, logging, error handler)

## Repositories
- [ ] repositories/base.py
- [ ] repositories per domain

## Services
- [ ] services (auth, project, upload, etc.)

## Parsers
- [ ] parsers (docx, pdf, epub, indd, txt)

## AI Engine
- [ ] comparison (embedding, similarity, change detection, etc.)
- [ ] correction_tracker
- [ ] recommendation
- [ ] trust_report generator

## Storage & Workers
- [ ] storage/s3.py
- [ ] workers/celery_app.py, tasks.py

## API
- [ ] api endpoints (auth, users, projects, uploads, versions, corrections, timeline, analysis, comparison, recommendation, reports, audit)
- [ ] websocket manager

## Testing
- [ ] tests (unit + integration)

## Docker & Docs
- [ ] Dockerfile, docker-compose.yml
- [ ] README.md
