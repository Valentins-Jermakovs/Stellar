"""Service for managing CV work experience entries."""

from datetime import date

from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CVExperience
from app.repositories import CacheRepository, CVExperienceRepository
from app.schemas import CVExperienceCreate, CVExperienceUpdate
from app.utils import DataNormalizer

from .ownership import CVOwnershipService


class CVExperienceService:
    """Handle work experience entries associated with CVs."""

    def __init__(self, session: AsyncSession, redis: Redis):
        self.session = session
        self.repository = CVExperienceRepository(session)
        self.ownership = CVOwnershipService(session)
        self.cache = CacheRepository(redis)

    async def _invalidate_cv_cache(self, cv_id: int) -> None:
        """Invalidate the cached CV details."""

        await self.cache.delete(f"cv:{cv_id}:detail")

    async def _get_experience(self, experience_id: int) -> CVExperience:
        """Retrieve an experience entry or raise a 404 error."""

        experience = await self.repository.get_by_id(experience_id)

        if experience is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Experience not found",
            )

        return experience

    async def _ensure_unique(
        self,
        cv_id: int,
        company: str,
        position: str,
        start_date: date,
        exclude_id: int | None = None,
    ) -> None:
        """Ensure that a work experience entry is unique within a CV."""

        existing = await self.repository.get_duplicate(
            cv_id=cv_id,
            company=company,
            position=position,
            start_date=start_date,
            exclude_id=exclude_id,
        )

        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This work experience already exists",
            )

    async def create(
        self,
        cv_id: int,
        user_id: int,
        data: CVExperienceCreate,
    ) -> CVExperience:
        """Create a work experience entry for a CV."""

        await self.ownership.verify_cv(cv_id, user_id)

        values = DataNormalizer.normalize_model(data)

        await self._ensure_unique(
            cv_id=cv_id,
            company=values["company"],
            position=values["position"],
            start_date=values["start_date"],
        )

        experience = CVExperience(cv_id=cv_id, **values)

        await self.repository.create(experience)
        await self.session.commit()
        await self.session.refresh(experience)

        await self._invalidate_cv_cache(cv_id)

        return experience

    async def update(
        self,
        experience_id: int,
        user_id: int,
        data: CVExperienceUpdate,
    ) -> CVExperience:
        """Update an existing work experience entry."""

        await self.ownership.verify_experience(experience_id, user_id)

        experience = await self._get_experience(experience_id)

        values = DataNormalizer.normalize_model(
            data,
            exclude_unset=True,
        )

        await self._ensure_unique(
            cv_id=experience.cv_id,
            company=values.get("company", experience.company),
            position=values.get("position", experience.position),
            start_date=values.get("start_date", experience.start_date),
            exclude_id=experience_id,
        )

        for field, value in values.items():
            setattr(experience, field, value)

        await self.repository.update(experience)
        await self.session.commit()
        await self.session.refresh(experience)

        await self._invalidate_cv_cache(experience.cv_id)

        return experience

    async def delete(
        self,
        experience_id: int,
        user_id: int,
    ) -> None:
        """Delete an existing work experience entry."""

        await self.ownership.verify_experience(experience_id, user_id)

        experience = await self._get_experience(experience_id)
        cv_id = experience.cv_id

        await self.repository.delete(experience)
        await self.session.commit()

        await self._invalidate_cv_cache(cv_id)