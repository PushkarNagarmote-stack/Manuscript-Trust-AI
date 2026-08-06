"""Document version repository for uploads and version ordering (TICKET-006/007)."""

from __future__ import annotations

import uuid
from typing import Any, Dict, Optional, Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import DocumentVersion
from app.models.enums import DocumentStatus
from app.models.file_metadata import FileMetadata
from app.repositories.base import BaseRepository


class DocumentRepository(BaseRepository[DocumentVersion]):
    """Repository for the DocumentVersion model."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize with the DocumentVersion model."""
        super().__init__(db, DocumentVersion)

    async def get_in_project(
        self, document_id: uuid.UUID, project_id: uuid.UUID
    ) -> Optional[DocumentVersion]:
        """Fetch a document scoped to a project.

        Args:
            document_id: The document UUID.
            project_id: The project UUID.

        Returns:
            The document or None.
        """
        return await self.get_by(id=document_id, project_id=project_id)

    async def list_in_project(
        self,
        project_id: uuid.UUID,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> Sequence[DocumentVersion]:
        """List documents in a project ordered by display_order.

        Args:
            project_id: The project UUID.
            skip: Pagination offset.
            limit: Pagination limit.

        Returns:
            A sequence of document versions.
        """
        stmt = (
            select(DocumentVersion)
            .where(DocumentVersion.project_id == project_id)
            .order_by(
                DocumentVersion.display_order.asc(),
                DocumentVersion.created_at.asc(),
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_next_version_number(self, project_id: uuid.UUID) -> int:
        """Compute the next version number for a project.

        Args:
            project_id: The project UUID.

        Returns:
            The next version number.
        """
        max_version = await self.db.execute(
            select(func.max(DocumentVersion.version_number)).where(
                DocumentVersion.project_id == project_id
            )
        )
        return (max_version.scalar() or 0) + 1

    async def get_max_display_order(self, project_id: uuid.UUID) -> int:
        """Compute the maximum display order for a project.

        Args:
            project_id: The project UUID.

        Returns:
            The current max display order (0 if none).
        """
        max_order = await self.db.execute(
            select(func.max(DocumentVersion.display_order)).where(
                DocumentVersion.project_id == project_id
            )
        )
        return max_order.scalar() or 0

    async def get_by_checksum(self, checksum_sha256: str) -> Optional[DocumentVersion]:
        """Fetch a document by its SHA-256 checksum (duplicate detection).

        Args:
            checksum_sha256: The SHA-256 checksum.

        Returns:
            The matching document or None.
        """
        return await self.get_by(checksum_sha256=checksum_sha256)

    async def reorder(
        self,
        project_id: uuid.UUID,
        ordered_ids: list[uuid.UUID],
    ) -> None:
        """Persist a new display order for documents in a project.

        Args:
            project_id: The project UUID.
            ordered_ids: Document IDs in the desired order.
        """
        for index, document_id in enumerate(ordered_ids):
            await self.update_by(
                {"display_order": index},
                id=document_id,
                project_id=project_id,
            )

    async def get_file_metadata(
        self, document_id: uuid.UUID
    ) -> Optional[FileMetadata]:
        """Fetch the file metadata for a document.

        Args:
            document_id: The document UUID.

        Returns:
            The file metadata or None.
        """
        stmt = select(FileMetadata).where(
            FileMetadata.document_version_id == document_id
        )
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def count_by_status(
        self, project_id: uuid.UUID, status: DocumentStatus
    ) -> int:
        """Count documents in a project with a given status.

        Args:
            project_id: The project UUID.
            status: The document status.

        Returns:
            The count.
        """
        return await self.count(project_id=project_id, status=status)

    async def create_file_metadata(self, values: Dict[str, Any]) -> FileMetadata:
        """Create a FileMetadata record for a document.

        Args:
            values: File metadata attribute values.

        Returns:
            The created FileMetadata instance.
        """
        metadata = FileMetadata(**values)
        self.db.add(metadata)
        await self.db.flush()
        return metadata
