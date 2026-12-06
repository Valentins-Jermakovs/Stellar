"""Service for managing projects associated with CVs."""

from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CVProject
from app.repositories import CacheRepository, CVProjectRepository
from app.schemas import CVProjectCreate, CVProjectUpdate
from app.utils import DataNormalizer

from .ownership import CVOwnershipService


class CVProjectService:
    """Handle project entries associated with CVs."""

    def __init__(self, session: AsyncSession, redis: Redis):
        self.session = session
        self.repository = CVProjectRepository(session)
        self.ownership = CVOwnershipService(session)
        self.cache = CacheRepository(redis)

    async def _invalidate_cv_cache(self, cv_id: int) -> None:
        """Invalidate cached CV details."""

        await self.cache.delete(f"cv:{cv_id}:detail")

    async def _get_project(self, project_id: int) -> CVProject:
        """Retrieve a project or raise a 404 error."""

        project = await self.repository.get_by_id(project_id)

        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found",
            )

        return project

    async def _ensure_unique_name(
        self,
        cv_id: int,
        name: str,
        exclude_id: int | None = None,
    ) -> None:
        """Ensure that a project name is unique within a CV."""

        existing = await self.repository.get_duplicate(
            cv_id=cv_id,
            name=name,
            exclude_id=exclude_id,
        )

        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This project already exists",
            )

    async def create(
        self,
        cv_id: int,
        user_id: int,
        data: CVProjectCreate,
    ) -> CVProject:
        """Create a project for a CV."""

        await self.ownership.verify_cv(cv_id, user_id)

        values = DataNormalizer.normalize_model(data)

        await self._ensure_unique_name(
            cv_id=cv_id,
            name=values["name"],
        )

        project = CVProject(cv_id=cv_id, **values)

        await self.repository.create(project)
        await self.session.commit()
        await self.session.refresh(project)

        await self._invalidate_cv_cache(cv_id)

        return project

    async def update(
        self,
        project_id: int,
        user_id: int,
        data: CVProjectUpdate,
    ) -> CVProject:
        """Update an existing project."""

        project = await self._get_project(project_id)
        await self.ownership.verify_cv(project.cv_id, user_id)

        values = DataNormalizer.normalize_model(
            data,
            exclude_unset=True,
        )

        await self._ensure_unique_name(
            cv_id=project.cv_id,
            name=values.get("name", project.name),
            exclude_id=project_id,
        )

        for field, value in values.items():
            setattr(project, field, value)

        await self.repository.update(project)
        await self.session.commit()
        await self.session.refresh(project)

        await self._invalidate_cv_cache(project.cv_id)

        return project

    async def delete(
        self,
        project_id: int,
        user_id: int,
    ) -> None:
        """Delete an existing project."""

        project = await self._get_project(project_id)
        await self.ownership.verify_cv(project.cv_id, user_id)

        cv_id = project.cv_id

        await self.repository.delete(project)
        await self.session.commit()

        await self._invalidate_cv_cache(cv_id)