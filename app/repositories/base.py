from typing import Generic, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import SQLModel, select


ModelType = TypeVar("ModelType", bound=SQLModel)


class BaseRepository(Generic[ModelType]):
    """Base repository providing common CRUD operations."""

    model: type[ModelType]

    def __init__(self, session: AsyncSession):
        self.session: AsyncSession = session

    async def create(self, instance: ModelType) -> ModelType:
        """Create and return a persisted entity."""

        self.session.add(instance)
        await self.session.flush()
        await self.session.refresh(instance)

        return instance

    async def get_by_id(self, instance_id: int) -> ModelType | None:
        """Retrieve an entity by its primary key."""

        result = await self.session.execute(
            select(self.model).where(self.model.id == instance_id)
        )

        return result.scalar_one_or_none()

    async def update(self, instance: ModelType) -> ModelType:
        """Flush changes and return the updated entity."""

        await self.session.flush()
        await self.session.refresh(instance)

        return instance

    async def delete(self, instance: ModelType) -> None:
        """Delete an entity."""

        await self.session.delete(instance)
        await self.session.flush()