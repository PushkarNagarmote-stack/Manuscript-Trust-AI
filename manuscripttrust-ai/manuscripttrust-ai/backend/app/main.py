"""ManuscriptTrust AI backend — FastAPI application entrypoint (Member D)."""

from __future__ import annotations

import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()  # loads backend/.env so GEMINI_API_KEY is available

from app.database import Base, engine
from app.routers import auth, jobs, reports, timeline
from app.routers.ai import router as ai_router
from app.seed_data import seed

Base.metadata.create_all(bind=engine)

# Seed demo data if the DB is empty (best-effort; safe to call repeatedly).
try:
    seed()
except Exception:  # noqa: BLE001 - non-blocking seed
    pass

app = FastAPI(
    title="ManuscriptTrust AI",
    version="0.1.0",
    description="Manuscript change detection, correction tracking, recommendation, and trust reports.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Member A's routers would be mounted here on integration.
# app.include_router(projects.router)  etc.

app.include_router(auth.router)
app.include_router(jobs.router)
app.include_router(reports.router)
app.include_router(timeline.router)
app.include_router(ai_router)


@app.get("/")
def root():
    return {"service": "ManuscriptTrust AI backend", "status": "ok", "member": "D"}


@app.get("/health")
def health():
    return {"status": "healthy"}
