"""Generic base repository implementing common CRUD operations.

Provides a type-safe, reusable repository base class following the
Repository Pattern. Concrete repositories subclass this and add
domain-specific queries.
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, Generic, List, Optional, Sequence, Type, TypeVar

from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Base class for all repositories."""

    def __init__(self, db: AsyncSession, model: Type[ModelType]) -> None:
        """Initialize the repository with a session and model class.

        Args:
            db: The async SQLAlchemy session.
            model: The ORM model class managed by this repository.
        """
        self.db = db
        self.model = model

    async def create(self, obj_in: Dict[str, Any]) -> ModelType:
        """Create a new record.

        Args:
            obj_in: A dict of attribute values.

        Returns:
            The created ORM instance.
        """
        obj = self.model(**obj_in)
        self.db.add(obj)
        await self.db.flush()
        return obj

    async def get(self, id: uuid.UUID) -> Optional[ModelType]:
        """Fetch a record by primary key.

        Args:
            id: The primary key value.

        Returns:
            The ORM instance or None.
        """
        return await self.db.get(self.model, id)

    async def get_by(self, **kwargs: Any) -> Optional[ModelType]:
        """Fetch the first record matching the given filters.

        Args:
            **kwargs: Column filters.

        Returns:
            The ORM instance or None.
        """
        stmt = select(self.model).filter_by(**kwargs)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        order_by: Optional[Any] = None,
        **filters: Any,
    ) -> Sequence[ModelType]:
        """List records with optional filters, pagination, and ordering.

        Args:
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            order_by: SQLAlchemy order expression(s).
            **filters: Column filters.

        Returns:
            A sequence of ORM instances.
        """
        stmt = select(self.model).filter_by(**filters).offset(skip).limit(limit)
        if order_by is not None:
            stmt = stmt.order_by(order_by)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def update(self, id: uuid.UUID, values: Dict[str, Any]) -> Optional[ModelType]:
        """Update a record in place.

        Args:
            id: The record primary key.
            values: Attribute values to update.

        Returns:
            The updated ORM instance or None if not found.
        """
        obj = await self.get(id)
        if not obj:
            return None
        for key, value in values.items():
            setattr(obj, key, value)
        await self.db.flush()
        return obj

    async def update_by(self, values: Dict[str, Any], **filters: Any) -> int:
        """Update matching rows via an UPDATE statement.

        Args:
            values: Attribute values to set.
            **filters: Column filters.

        Returns:
            The number of rows updated.
        """
        stmt = (
            update(self.model)
            .filter_by(**filters)
            .values(**values)
            .execution_options(synchronize_session="fetch")
        )
        result = await self.db.execute(stmt)
        return result.rowcount or 0

    async def delete(self, id: uuid.UUID) -> bool:
        """Delete a record by primary key.

        Args:
            id: The record primary key.

        Returns:
            True if a record was deleted.
        """
        obj = await self.get(id)
        if not obj:
            return False
        await self.db.delete(obj)
        await self.db.flush()
        return True

    async def delete_by(self, **filters: Any) -> int:
        """Delete matching rows via a DELETE statement.

        Args:
            **filters: Column filters.

        Returns:
            The number of rows deleted.
        """
        stmt = delete(self.model).filter_by(**filters)
        result = await self.db.execute(stmt)
        return result.rowcount or 0

    async def count(self, **filters: Any) -> int:
        """Count records matching the given filters.

        Args:
            **filters: Column filters.

        Returns:
            The number of matching records.
        """
        stmt = select(self.model.id).filter_by(**filters)
        result = await self.db.execute(stmt)
        return len(result.all())

    async def exists(self, **filters: Any) -> bool:
        """Check whether at least one record matches the filters.

        Args:
            **filters: Column filters.

        Returns:
            True if a matching record exists.
        """
        stmt = select(self.model.id).filter_by(**filters).limit(1)
        result = await self.db.execute(stmt)
        return result.first() is not None
