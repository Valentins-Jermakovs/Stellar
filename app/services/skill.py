"""Services for managing the global skill catalog and CV skill associations."""

from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CVSkill, Skill
from app.repositories import (
    CacheRepository,
    CVSkillRepository,
    SkillRepository,
)
from app.schemas import (
    CVSkillCreate,
    CVSkillUpdate,
    SkillCreate,
)
from app.utils import DataNormalizer

from .ownership import CVOwnershipService


class SkillService:
    """Manage the global skill catalog."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = SkillRepository(session)

    async def create(self, data: SkillCreate) -> Skill:
        """Create a skill or return an existing one."""

        values = DataNormalizer.normalize_model(data)
        existing = await self.repository.get_by_name(values["name"])

        if existing is not None:
            return existing

        skill = Skill(name=values["name"])

        await self.repository.create(skill)
        await self.session.commit()
        await self.session.refresh(skill)

        return skill

    async def get_by_id(self, skill_id: int) -> Skill:
        """Retrieve a skill by ID."""

        skill = await self.repository.get_by_id(skill_id)

        if skill is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Skill not found",
            )

        return skill

    async def search(self, query: str | None = None) -> list[Skill]:
        """Search the global skill catalog."""

        if query is not None:
            query = DataNormalizer.normalize_string(query) or None

        return await self.repository.search(query=query, limit=10)


class CVSkillService:
    """Manage skill associations with CVs."""

    def __init__(self, session: AsyncSession, redis: Redis):
        self.session = session
        self.repository = CVSkillRepository(session)
        self.skill_repository = SkillRepository(session)
        self.ownership = CVOwnershipService(session)
        self.cache = CacheRepository(redis)

    async def _invalidate_cv_cache(self, cv_id: int) -> None:
        """Invalidate cached CV details."""

        await self.cache.delete(f"cv:{cv_id}:detail")

    async def _get_cv_skill(self, cv_id: int, skill_id: int) -> CVSkill:
        """Retrieve a CV skill association or raise a 404 error."""

        cv_skill = await self.repository.get(cv_id, skill_id)

        if cv_skill is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="CV skill not found",
            )

        return cv_skill

    async def add(
        self,
        cv_id: int,
        user_id: int,
        data: CVSkillCreate,
    ) -> CVSkill:
        """Add a global skill to a CV."""

        await self.ownership.verify_cv(cv_id, user_id)

        skill = await self.skill_repository.get_by_id(data.skill_id)

        if skill is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Skill not found",
            )

        existing = await self.repository.get(cv_id, data.skill_id)

        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Skill already added to CV",
            )

        values = DataNormalizer.normalize_model(data)
        cv_skill = CVSkill(cv_id=cv_id, **values)

        await self.repository.create(cv_skill)
        await self.session.commit()

        await self._invalidate_cv_cache(cv_id)

        return cv_skill

    async def update(
        self,
        cv_id: int,
        user_id: int,
        skill_id: int,
        data: CVSkillUpdate,
    ) -> CVSkill:
        """Update a skill association in a CV."""

        await self.ownership.verify_cv(cv_id, user_id)

        cv_skill = await self._get_cv_skill(cv_id, skill_id)

        values = DataNormalizer.normalize_model(
            data,
            exclude_unset=True,
        )

        for field, value in values.items():
            setattr(cv_skill, field, value)

        await self.repository.update(cv_skill)
        await self.session.commit()
        await self.session.refresh(cv_skill)

        await self._invalidate_cv_cache(cv_id)

        return cv_skill

    async def delete(
        self,
        cv_id: int,
        user_id: int,
        skill_id: int,
    ) -> None:
        """Remove a skill association from a CV."""

        await self.ownership.verify_cv(cv_id, user_id)

        cv_skill = await self._get_cv_skill(cv_id, skill_id)

        await self.repository.delete(cv_skill)
        await self.session.commit()

        await self._invalidate_cv_cache(cv_id)