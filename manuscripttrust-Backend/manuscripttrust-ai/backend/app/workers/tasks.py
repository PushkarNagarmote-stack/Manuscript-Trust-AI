"""Celery background tasks for ManuscriptTrust AI.

Includes async upload processing and scheduled maintenance tasks such as
audit log retention cleanup and expired refresh token purging.
"""

from __future__ import annotations

import asyncio
import uuid

from sqlalchemy import delete, func, select

from app.core.config import settings
from app.core.security import compute_sha256
from app.database.session import SyncSessionLocal
from app.models.audit import AuditLog
from app.models.document import DocumentVersion
from app.models.enums import AuditAction, AuditStatus, DocumentStatus
from app.models.file_metadata import FileMetadata
from app.models.token import RefreshToken
from app.parsers.parser import parse_document
from app.storage.s3 import storage_service
from app.utils.file_validator import detect_format, validate_file_async
from app.utils.logging import get_logger
from app.workers.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task(
    name="app.workers.tasks.process_upload_task",
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
    max_retries=3,
    default_retry_delay=5,
)
def process_upload_task(
    self,
    project_id: str,
    user_id: str,
    filename: str,
    mime_type: str,
    content: str,
    title: str | None = None,
) -> str:
    """Asynchronously validate, store, and persist an uploaded document.

    Args:
        self: The bound task instance.
        project_id: The project UUID string.
        user_id: The uploading user UUID string.
        filename: The original filename.
        mime_type: The declared MIME type.
        content: The file bytes as a hex string.
        title: Optional document title.

    Returns:
        The created document UUID string.

    Raises:
        Exception: Reprocessed by Celery retry policy on failure.
    """
    logger.info(
        "Processing async upload project={} user={} file={}",
        project_id,
        user_id,
        filename,
    )
    try:
        data = bytes.fromhex(content)
        size_bytes = len(data)
        checksum = compute_sha256(data)

        with SyncSessionLocal() as db:
            # Duplicate detection
            existing = db.execute(
                select(DocumentVersion).where(
                    DocumentVersion.checksum_sha256 == checksum
                )
            ).scalars().first()
            if existing:
                logger.warning("Duplicate async upload rejected: {}", checksum)
                return str(existing.id)

            # Run the validation pipeline (async wrapper)
            validation = asyncio.run(
                validate_file_async(filename, mime_type, size_bytes, data)
            )
            fmt = validation["format"]
            parsed = parse_document(fmt, data, filename)

            # Version number and display order
            max_version = db.execute(
                select(func.max(DocumentVersion.version_number)).where(
                    DocumentVersion.project_id == uuid.UUID(project_id)
                )
            ).scalar()
            version_number = (max_version or 0) + 1

            max_order = db.execute(
                select(func.max(DocumentVersion.display_order)).where(
                    DocumentVersion.project_id == uuid.UUID(project_id)
                )
            ).scalar()
            display_order = (max_order or 0) + 1

            document = DocumentVersion(
                project_id=uuid.UUID(project_id),
                uploaded_by=uuid.UUID(user_id),
                version_number=version_number,
                title=title or filename,
                original_filename=filename,
                stored_filename=validation["safe_filename"],
                format=fmt,
                size_bytes=size_bytes,
                checksum_sha256=checksum,
                mime_type=mime_type,
                status=DocumentStatus.PROCESSED,
                display_order=display_order,
                latest=True,
                page_count=parsed.get("page_count"),
                word_count=parsed.get("word_count"),
                content_text=parsed.get("content_text"),
            )
            db.add(document)
            db.flush()

            object_key = storage_service.build_object_key(
                uuid.UUID(project_id), document.id, validation["safe_filename"]
            )
            storage_service.upload_bytes(
                object_key, data, mime_type, metadata={"checksum": checksum}
            )

            metadata = FileMetadata(
                document_version_id=document.id,
                bucket=storage_service.bucket,
                object_key=object_key,
                storage_backend="minio",
                original_name=filename,
                safe_filename=validation["safe_filename"],
                extension=filename.rsplit(".", 1)[-1].lower(),
                mime_type=mime_type,
                size_bytes=size_bytes,
                checksum_sha256=checksum,
                validation_status=validation["validation_status"],
                is_duplicate=False,
                virus_scan_result=validation["virus_scan_result"],
            )
            db.add(metadata)
            db.commit()
            logger.info("Async upload persisted: {}", document.id)
            return str(document.id)
    except Exception:
        logger.exception("Async upload task failed for {}", filename)
        raise self.retry()


@celery_app.task(name="app.workers.tasks.cleanup_old_audit_logs")
def cleanup_old_audit_logs() -> int:
    """Scheduled task to purge audit logs beyond the retention window.

    Returns:
        The number of deleted audit logs.
    """
    from datetime import datetime, timedelta, timezone

    cutoff = datetime.now(timezone.utc) - timedelta(
        days=settings.AUDIT_LOG_RETENTION_DAYS
    )
    with SyncSessionLocal() as db:
        result = db.execute(delete(AuditLog).where(AuditLog.created_at < cutoff))
        db.commit()
        deleted = result.rowcount or 0
        logger.info("Audit cleanup removed {} entries", deleted)
        return deleted


@celery_app.task(name="app.workers.tasks.cleanup_expired_refresh_tokens")
def cleanup_expired_refresh_tokens() -> int:
    """Scheduled task to delete expired refresh tokens.

    Returns:
        The number of deleted tokens.
    """
    from datetime import datetime, timezone

    with SyncSessionLocal() as db:
        result = db.execute(
            delete(RefreshToken).where(
                RefreshToken.expires_at < datetime.now(timezone.utc)
            )
        )
        db.commit()
        deleted = result.rowcount or 0
        logger.info("Token cleanup removed {} expired tokens", deleted)
        return deleted
