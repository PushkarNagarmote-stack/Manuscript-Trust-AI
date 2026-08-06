"""Seed demo data (>=4 versions, >=5 corrections) for a demo user/project.

Run standalone:  python -m app.seed_data
"""

from __future__ import annotations

from datetime import datetime

from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.models import (
    AnalysisJob,
    Correction,
    CorrectionTimelineEntry,
    ManuscriptVersion,
    Project,
    TrustReport,
    User,
)


def seed(force: bool = False) -> dict:
    """Create tables and insert demo data. Returns a summary dict."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    if force:
        db.query(AnalysisJob).delete()
        db.query(TrustReport).delete()
        db.query(CorrectionTimelineEntry).delete()
        db.query(Correction).delete()
        db.query(ManuscriptVersion).delete()
        db.query(Project).delete()
        db.query(User).delete()
        db.commit()

    user = db.query(User).filter(User.email == "editor@example.com").first()
    if not user:
        user = User(
            email="editor@example.com",
            password_hash=hash_password("password123"),
            role="editor",
            created_at=datetime.utcnow(),
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    project = db.query(Project).filter(Project.title == "Demo Manuscript").first()
    if not project:
        project = Project(
            title="Demo Manuscript",
            description="Seed project for ManuscriptTrust AI demo.",
            owner_id=user.id,
            created_at=datetime.utcnow(),
        )
        db.add(project)
        db.commit()
        db.refresh(project)

    # 4 versions
    if db.query(ManuscriptVersion).filter(ManuscriptVersion.project_id == project.id).count() == 0:
        for i, (fname, ftype) in enumerate([
            ("manuscript_v1.docx", "DOCX"),
            ("manuscript_v2.docx", "DOCX"),
            ("manuscript_v3.pdf", "PDF"),
            ("manuscript_v4.docx", "DOCX"),
        ]):
            db.add(ManuscriptVersion(
                project_id=project.id,
                filename=fname,
                file_type=ftype,
                sequence_order=i,
                text_snapshot=f"Version {i + 1} text content " * 10,
                created_at=datetime.utcnow(),
            ))
        db.commit()

    # 5 corrections
    if db.query(Correction).filter(Correction.project_id == project.id).count() == 0:
        corrections = [
            ("Change 'shows that' to 'demonstrate that'", "The data shows that", "high"),
            ("Replace 'over a long period' with 'over time'", "over a long period", "medium"),
            ("Fix spelling of 'recieve' to 'receive'", "recieve", "low"),
            ("Remove redundant phrase 'in other words'", "in other words", "low"),
            ("Clarify 'the results are clear' to 'the results are robust'", "The results are clear", "high"),
        ]
        for corr_id, (text, original, importance) in enumerate(corrections, start=1):
            corr = Correction(
                project_id=project.id,
                correction_text=text,
                original_text=original,
                importance=importance,
                status="applied" if corr_id <= 3 else "not_found",
                first_appeared_version=1,
                final_outcome="applied" if corr_id <= 3 else "unresolved",
                confidence=0.9 if corr_id <= 3 else 0.0,
                created_at=datetime.utcnow(),
            )
            db.add(corr)
            db.flush()
            # two timeline entries for the first few
            db.add(CorrectionTimelineEntry(
                correction_id=corr.id,
                sequence_order=0,
                version_id=project.versions[0].id if project.versions else None,
                state="not_found",
                confidence=0.0,
                updated_at=datetime.utcnow(),
            ))
        db.commit()

    db.close()

    return {
        "user_id": user.id,
        "email": user.email,
        "password": "password123",
        "project_id": project.id,
        "project_title": project.title,
    }


if __name__ == "__main__":
    info = seed(force=True)
    print("Seeded demo data:")
    for k, v in info.items():
        print(f"  {k}: {v}")
