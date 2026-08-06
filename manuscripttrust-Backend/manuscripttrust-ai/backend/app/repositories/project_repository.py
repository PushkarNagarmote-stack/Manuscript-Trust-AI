"""Project repository for project management (TICKET-004/005)."""

from __future__ import annotations

import uuid
from typing import Any, Dict, Optional, Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import DocumentVersion
from app.models.enums import AnalysisStatus, ProjectStatus
from app.models.job import AnalysisJob
from app.models.member import ProjectMember
from app.models.project import Project
from app.models.recommendation import Recommendation
from app.models.trust_report import TrustReport
from app.repositories.base import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    """Repository for the Project model."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize with the Project model."""
        super().__init__(db, Project)

    async def get_active(self, project_id: uuid.UUID) -> Optional[Project]:
        """Fetch an active (non-deleted) project.

        Args:
            project_id: The project UUID.

        Returns:
            The project or None.
        """
        return await self.get_by(id=project_id, status=ProjectStatus.ACTIVE)

    async def list_for_user(
        self,
        user_id: uuid.UUID,
        *,
        skip: int = 0,
        limit: int = 100,
        include_archived: bool = False,
    ) -> Sequence[Project]:
        """List projects the user owns or belongs to.

        Args:
            user_id: The user UUID.
            skip: Pagination offset.
            limit: Pagination limit.
            include_archived: Whether to include archived projects.

Returns:
            A sequence of projects.
        """
        # Query owned projects and joined projects separately,
        # then deduplicate in memory.
        owned = select(Project).where(
            Project.owner_id == user_id,
            Project.status != ProjectStatus.DELETED,
        )
        if not include_archived:
            owned = owned.where(Project.status != ProjectStatus.ARCHIVED)
        owned = owned.offset(skip).limit(limit).order_by(Project.created_at.desc())

        joined = (
            select(Project)
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(
                ProjectMember.user_id == user_id,
                Project.status != ProjectStatus.DELETED,
            )
        )
        if not include_archived:
            joined = joined.where(Project.status != ProjectStatus.ARCHIVED)
        joined = joined.offset(skip).limit(limit).order_by(Project.created_at.desc())

        owned_result = await self.db.execute(owned)
        joined_result = await self.db.execute(joined)
        seen = set()
        projects: list[Project] = []
        for project in [*owned_result.scalars().all(), *joined_result.scalars().all()]:
            if project.id not in seen:
                seen.add(project.id)
                projects.append(project)
        return projects[:limit]

    async def get_members(self, project_id: uuid.UUID) -> Sequence[ProjectMember]:
        """List members of a project.

        Args:
            project_id: The project UUID.

        Returns:
            A sequence of project members.
        """
        stmt = (
            select(ProjectMember)
            .where(ProjectMember.project_id == project_id)
            .order_by(ProjectMember.created_at.asc())
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_member(
        self, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> Optional[ProjectMember]:
        """Fetch a specific member of a project.

        Args:
            project_id: The project UUID.
            user_id: The user UUID.

        Returns:
            The member association or None.
        """
        return await self.db.execute(
            select(ProjectMember).where(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user_id,
            )
        ).scalar_one_or_none()

    async def add_member(self, values: Dict[str, Any]) -> ProjectMember:
        """Add a member to a project.

        Args:
            values: Member attributes.

        Returns:
            The created ProjectMember.
        """
        member = ProjectMember(**values)
        self.db.add(member)
        await self.db.flush()
        return member

    async def update_member_role(
        self, project_id: uuid.UUID, user_id: uuid.UUID, role: Any
    ) -> Optional[ProjectMember]:
        """Update a member's role in a project.

        Args:
            project_id: The project UUID.
            user_id: The user UUID.
            role: The new role.

        Returns:
            The updated member or None.
        """
        member = await self.get_member(project_id, user_id)
        if not member:
            return None
        member.role = role
        await self.db.flush()
        return member

    async def remove_member(self, project_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        """Remove a member from a project.

        Args:
            project_id: The project UUID.
            user_id: The user UUID.

        Returns:
            True if a member was removed.
        """
        return await self.delete_by(project_id=project_id, user_id=user_id) > 0

    # ------------------------------------------------------------------
    # Dashboard aggregation (TICKET-005)
    # ------------------------------------------------------------------

    async def get_dashboard_stats(self, project_id: uuid.UUID) -> Dict[str, Any]:
        """Compute aggregated dashboard statistics for a project.

        Args:
            project_id: The project UUID.

        Returns:
            A dict of aggregated counts.
        """
        # Uploaded documents count
        docs_count = await self.db.execute(
            select(func.count(DocumentVersion.id)).where(
                DocumentVersion.project_id == project_id
            )
        )
        uploaded_documents = docs_count.scalar() or 0

        # Analysis jobs counts
        completed_analysis = await self.db.execute(
            select(func.count(AnalysisJob.id)).where(
                AnalysisJob.project_id == project_id,
                AnalysisJob.status == AnalysisStatus.COMPLETED,
            )
        )
        pending_analysis = await self.db.execute(
            select(func.count(AnalysisJob.id)).where(
                AnalysisJob.project_id == project_id,
                AnalysisJob.status.in_(
                    [AnalysisStatus.PENDING, AnalysisStatus.QUEUED, AnalysisStatus.RUNNING]
                ),
            )
        )

        # Reports count
        reports_count = await self.db.execute(
            select(func.count(TrustReport.id))
            .join(AnalysisJob, AnalysisJob.id == TrustReport.analysis_job_id)
            .where(AnalysisJob.project_id == project_id)
        )

        # Corrections count
        corrections_count = await self.db.execute(
            select(func.count(Recommendation.id))
            .join(AnalysisJob, AnalysisJob.id == Recommendation.analysis_job_id)
            .where(AnalysisJob.project_id == project_id)
        )

        # Latest activity: most recent analysis job
        latest_activity = await self.db.execute(
            select(AnalysisJob)
            .where(AnalysisJob.project_id == project_id)
            .order_by(AnalysisJob.created_at.desc())
            .limit(1)
        )
        latest_job = latest_activity.scalars().first()

        return {
            "project_id": str(project_id),
            "uploaded_documents_count": uploaded_documents,
            "completed_analysis": completed_analysis.scalar() or 0,
            "pending_analysis": pending_analysis.scalar() or 0,
            "reports_count": reports_count.scalar() or 0,
            "corrections_count": corrections_count.scalar() or 0,
            "latest_activity": {
                "type": latest_job.analysis_type.value if latest_job else None,
                "status": latest_job.status.value if latest_job else None,
                "created_at": latest_job.created_at.isoformat() if latest_job else None,
            }
            if latest_job
            else None,
        }
