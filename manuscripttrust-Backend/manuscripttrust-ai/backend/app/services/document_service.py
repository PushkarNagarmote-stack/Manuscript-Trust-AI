"""Document upload and version ordering service (TICKET-006/007).

Implements multi-format upload, async upload job dispatch, checksum
generation, S3/MinIO storage integration, and drag-drop persistence.
"""

from __future__ import annotations

import uuid
from typing import Dict, List, Optional, Sequence

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import compute_sha256
from app.models.document import DocumentVersion
from app.models.enums import AuditAction, AuditStatus, DocumentStatus
from app.models.file_metadata import FileMetadata
from app.models.project import Project
from app.models.user import User
from app.parsers.parser import parse_document
from app.repositories.audit_repository import AuditRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.project_repository import ProjectRepository
from app.storage.s3 import StorageService, storage_service
from app.utils.file_validator import detect_format, validate_file_async
from app.utils.logging import get_logger

logger = get_logger(__name__)


class UploadService:
    """Business logic for document uploads and version ordering."""

    def __init__(
        self,
        db: AsyncSession,
        storage: Optional[StorageService] = None,
    ) -> None:
        """Initialize the service with repositories and storage."""
        self.db = db
        self.documents = DocumentRepository(db)
        self.projects = ProjectRepository(db)
        self.audit = AuditRepository(db)
        self.storage = storage or storage_service

    # ------------------------------------------------------------------
    # Authorization helper
    # ------------------------------------------------------------------

    async def _require_project(self, project_id: uuid.UUID, user: User) -> Project:
        """Fetch a project and verify the user is a member/owner.

        Args:
            project_id: The project UUID.
            user: The current user.

        Returns:
            The project.

        Raises:
            NotFoundError: If the project does not exist.
        """
        project = await self.projects.get_active(project_id)
        if project is None:
            raise NotFoundError("Project not found", error_code="PROJECT_NOT_FOUND")
        # Verify membership or ownership
        if project.owner_id == user.id:
            return project
        member = await self.projects.get_member(project_id, user.id)
        if member is None:
            raise NotFoundError("Project not found", error_code="PROJECT_NOT_FOUND")
        return project

    # ------------------------------------------------------------------
    # Single-file upload (TICKET-006)
    # ------------------------------------------------------------------

    async def upload_single(
        self,
        project_id: uuid.UUID,
        file: UploadFile,
        user: User,
        *,
        title: Optional[str] = None,
    ) -> DocumentVersion:
        """Upload a single validated file and persist its metadata.

        Args:
            project_id: The project UUID.
            file: The uploaded file.
            user: The current user.
            title: Optional document title.

        Returns:
            The created DocumentVersion.

        Raises:
            FileValidationError: For validation failures.
            DuplicateFileError: If the file already exists.
        """
        await self._require_project(project_id, user)

        data = await file.read()
        size_bytes = len(data)
        mime_type = file.content_type or "application/octet-stream"
        filename = file.filename or "untitled"

        # Duplicate detection by checksum
        checksum = compute_sha256(data)
        existing = await self.documents.get_by_checksum(checksum)
        existing_checksum = existing.checksum_sha256 if existing else None

        # Full validation pipeline
        validation = await validate_file_async(
            filename,
            mime_type,
            size_bytes,
            data,
            existing_checksum=existing_checksum,
        )

        fmt = validation["format"]
        doc_format = detect_format(filename)

        # Parse content
        parsed = parse_document(fmt, data, filename)

        # Compute version number and display order
        version_number = await self.documents.get_next_version_number(project_id)
        display_order = (await self.documents.get_max_display_order(project_id)) + 1

        # Create the document version
        document = await self.documents.create(
            {
                "project_id": project_id,
                "uploaded_by": user.id,
                "version_number": version_number,
                "title": title or filename,
                "original_filename": filename,
                "stored_filename": validation["safe_filename"],
                "format": doc_format,
                "size_bytes": size_bytes,
                "checksum_sha256": checksum,
                "mime_type": mime_type,
                "status": DocumentStatus.PROCESSED,
                "display_order": display_order,
                "latest": True,
                "page_count": parsed.get("page_count"),
                "word_count": parsed.get("word_count"),
                "content_text": parsed.get("content_text"),
            }
        )

        # Build object key and upload to storage
        object_key = self.storage.build_object_key(
            project_id, document.id, validation["safe_filename"]
        )
        self.storage.upload_bytes(
            object_key, data, mime_type, metadata={"checksum": checksum}
        )

        # Save file metadata
        await self.documents.create_file_metadata(
            {
                "document_version_id": document.id,
                "bucket": self.storage.bucket,
                "object_key": object_key,
                "storage_backend": "minio",
                "original_name": filename,
                "safe_filename": validation["safe_filename"],
                "extension": filename.rsplit(".", 1)[-1].lower(),
                "mime_type": mime_type,
                "size_bytes": size_bytes,
                "checksum_sha256": checksum,
                "validation_status": validation["validation_status"],
                "is_duplicate": False,
                "virus_scan_result": validation["virus_scan_result"],
                "validation_message": None,
            }
        )

        await self.db.commit()
        await self.db.refresh(document)

        await self.audit.record(
            action=AuditAction.UPLOAD,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="document",
            resource_id=str(document.id),
            metadata={
                "project_id": str(project_id),
                "filename": filename,
                "checksum": checksum[:16],
                "format": fmt.value if fmt else None,
            },
        )
        await self.db.commit()

        logger.info("Document uploaded: {} in project {}", document.id, project_id)
        return document

    # ------------------------------------------------------------------
    # Multi-file upload (TICKET-006)
    # ------------------------------------------------------------------

    async def upload_many(
        self,
        project_id: uuid.UUID,
        files: List[UploadFile],
        user: User,
    ) -> Dict[str, List[dict]]:
        """Upload multiple files; collect per-file successes and failures.

        Args:
            project_id: The project UUID.
            files: The uploaded files.
            user: The current user.

        Returns:
            A dict with 'uploaded' and 'failed' lists.
        """
        uploaded: List[dict] = []
        failed: List[dict] = []
        for file in files:
            try:
                document = await self.upload_single(project_id, file, user)
                uploaded.append(
                    {
                        "document": document,
                        "message": "Uploaded successfully",
                    }
                )
            except Exception as exc:  # noqa: BLE001
                logger.warning("Upload failed for {}: {}", file.filename, exc)
                failed.append(
                    {
                        "filename": file.filename,
                        "error": str(exc),
                        "error_code": getattr(exc, "error_code", "UPLOAD_FAILED"),
                    }
                )
        return {"uploaded": uploaded, "failed": failed}

    # ------------------------------------------------------------------
    # Async upload (TICKET-006)
    # ------------------------------------------------------------------

    async def queue_async_upload(
        self,
        project_id: uuid.UUID,
        file: UploadFile,
        user: User,
        *,
        title: Optional[str] = None,
    ) -> str:
        """Queue an async upload task via Celery.

        Args:
            project_id: The project UUID.
            file: The uploaded file.
            user: The current user.
            title: Optional document title.

        Returns:
            The Celery task ID.

        Raises:
            ConflictError: If the file already exists (quick check).
        """
        await self._require_project(project_id, user)
        data = await file.read()
        checksum = compute_sha256(data)
        existing = await self.documents.get_by_checksum(checksum)
        if existing is not None:
            raise ConflictError(
                "A file with identical content already exists",
                error_code="DUPLICATE_FILE",
            )

        from app.workers.tasks import process_upload_task

        task = process_upload_task.delay(
            project_id=str(project_id),
            user_id=str(user.id),
            filename=file.filename,
            mime_type=file.content_type or "application/octet-stream",
            content=data.hex(),
            title=title,
        )
        return task.id

    # ------------------------------------------------------------------
    # Querying (TICKET-006)
    # ------------------------------------------------------------------

    async def list_documents(
        self,
        project_id: uuid.UUID,
        user: User,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> Sequence[DocumentVersion]:
        """List documents in a project.

        Args:
            project_id: The project UUID.
            user: The current user.
            skip: Pagination offset.
            limit: Pagination limit.

        Returns:
            A sequence of document versions.
        """
        await self._require_project(project_id, user)
        return await self.documents.list_in_project(project_id, skip=skip, limit=limit)

    async def get_document(
        self, project_id: uuid.UUID, document_id: uuid.UUID, user: User
    ) -> DocumentVersion:
        """Fetch a single document in a project.

        Args:
            project_id: The project UUID.
            document_id: The document UUID.
            user: The current user.

        Returns:
            The document version.

        Raises:
            NotFoundError: If the document is not found.
        """
        await self._require_project(project_id, user)
        document = await self.documents.get_in_project(document_id, project_id)
        if document is None:
            raise NotFoundError("Document not found", error_code="DOCUMENT_NOT_FOUND")
        return document

    async def get_download_info(
        self, project_id: uuid.UUID, document_id: uuid.UUID, user: User
    ) -> dict:
        """Generate a signed download URL for a document.

        Args:
            project_id: The project UUID.
            document_id: The document UUID.
            user: The current user.

        Returns:
            A dict with download info.

        Raises:
            NotFoundError: If the document is not found.
        """
        document = await self.get_document(project_id, document_id, user)
        metadata = await self.documents.get_file_metadata(document.id)
        if metadata is None:
            raise NotFoundError(
                "File metadata not found", error_code="FILE_METADATA_NOT_FOUND"
            )
        url = self.storage.generate_signed_url(metadata.object_key, expires_in=3600)

        await self.audit.record(
            action=AuditAction.DOWNLOAD,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="document",
            resource_id=str(document.id),
            metadata={"project_id": str(project_id)},
        )
        await self.db.commit()
        return {
            "document_id": str(document.id),
            "filename": document.original_filename,
            "url": url,
            "expires_in": 3600,
        }

    # ------------------------------------------------------------------
    # Version ordering (TICKET-007)
    # ------------------------------------------------------------------

    async def reorder_documents(
        self,
        project_id: uuid.UUID,
        ordered_ids: List[uuid.UUID],
        user: User,
    ) -> List[uuid.UUID]:
        """Persist a drag-drop ordering of documents.

        Args:
            project_id: The project UUID.
            ordered_ids: Document IDs in the new order.
            user: The current user.

        Returns:
            The persisted ordered document IDs.

        Raises:
            NotFoundError: If a provided document is not in the project.
            ConflictError: If the ordering is invalid.
        """
        await self._require_project(project_id, user)

        # Validate the ordering
        if len(set(ordered_ids)) != len(ordered_ids):
            raise ConflictError(
                "Ordering contains duplicate document IDs",
                error_code="INVALID_ORDER",
            )

        existing = await self.documents.list_in_project(project_id)
        existing_ids = {doc.id for doc in existing}
        for doc_id in ordered_ids:
            if doc_id not in existing_ids:
                raise NotFoundError(
                    "Document not found in project",
                    error_code="DOCUMENT_NOT_FOUND",
                    details={"document_id": str(doc_id)},
                )

        # Reorder
        await self.documents.reorder(project_id, ordered_ids)
        await self.db.commit()

        await self.audit.record(
            action=AuditAction.VERSION_REORDER,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="project",
            resource_id=str(project_id),
            metadata={"ordered_ids": [str(d) for d in ordered_ids]},
        )
        await self.db.commit()
        return ordered_ids

    async def delete_document(
        self,
        project_id: uuid.UUID,
        document_id: uuid.UUID,
        user: User,
    ) -> None:
        """Delete a document and its stored object.

        Args:
            project_id: The project UUID.
            document_id: The document UUID.
            user: The current user.

        Raises:
            NotFoundError: If the document is not found.
        """
        document = await self.get_document(project_id, document_id, user)
        metadata = await self.documents.get_file_metadata(document.id)
        if metadata is not None:
            self.storage.delete_object(metadata.object_key)

        await self.documents.delete_by(id=document.id, project_id=project_id)
        await self.db.commit()

        await self.audit.record(
            action=AuditAction.DOCUMENT_DELETE,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="document",
            resource_id=str(document.id),
            metadata={"project_id": str(project_id)},
        )
        await self.db.commit()
