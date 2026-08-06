# =========================================================
# ManuscriptTrust AI - Backend Dockerfile
# Multi-stage build for production-ready FastAPI deployment
# =========================================================

FROM python:3.12-slim AS base

# Prevent Python from writing .pyc files and buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System dependencies for psycopg2, lxml, and document parsing
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
        libxml2 \
        libxslt1.1 \
        gcc \
        curl \
    && rm -rf /var/lib/apt/lists/*

# ------------------------------------------------------------------
# Builder stage: install Python dependencies
# ------------------------------------------------------------------
FROM base AS builder

COPY requirements.txt .
RUN pip install --prefix=/install --upgrade pip && \
    pip install --prefix=/install -r requirements.txt

# ------------------------------------------------------------------
# Runtime stage
# ------------------------------------------------------------------
FROM base AS runtime

COPY --from=builder /install /usr/local

# Create a non-root user for security
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Copy application code
COPY . .

# Create necessary directories with proper ownership
RUN mkdir -p /app/logs && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command: run with uvicorn
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers ${WORKERS:-2}"]
