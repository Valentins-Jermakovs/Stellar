"""Service for managing CV education entries."""

from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CVEducation
from app.repositories import CacheRepository, CVEducationRepository
from app.schemas import CVEducationCreate, CVEducationUpdate
from app.utils import DataNormalizer

from .ownership import CVOwnershipService


class CVEducationService:
    """Handle education entries associated with CVs."""

    def __init__(self, session: AsyncSession, redis: Redis):
        self.session = session
        self.repository = CVEducationRepository(session)
        self.ownership = CVOwnershipService(session)
        self.cache = CacheRepository(redis)

    async def _invalidate_cv_cache(self, cv_id: int) -> None:
        """Invalidate the cached CV details."""

        await self.cache.delete(f"cv:{cv_id}:detail")

    async def _get_education(self, education_id: int) -> CVEducation:
        """Retrieve an education entry or raise a 404 error."""

        education = await self.repository.get_by_id(education_id)

        if education is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Education not found",
            )

        return education

    async def _ensure_unique(
        self,
        cv_id: int,
        institution: str,
        degree: str | None,
        field_of_study: str | None,
        start_date,
        exclude_id: int | None = None,
    ) -> None:
        """Ensure that an education entry is unique within a CV."""

        existing = await self.repository.get_duplicate(
            cv_id=cv_id,
            institution=institution,
            degree=degree,
            field_of_study=field_of_study,
            start_date=start_date,
            exclude_id=exclude_id,
        )

        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This education entry already exists",
            )

    async def create(
        self,
        cv_id: int,
        user_id: int,
        data: CVEducationCreate,
    ) -> CVEducation:
        """Create an education entry for a CV."""

        await self.ownership.verify_cv(cv_id, user_id)

        values = DataNormalizer.normalize_model(data)

        await self._ensure_unique(
            cv_id=cv_id,
            institution=values["institution"],
            degree=values.get("degree"),
            field_of_study=values.get("field_of_study"),
            start_date=values.get("start_date"),
        )

        education = CVEducation(cv_id=cv_id, **values)

        await self.repository.create(education)
        await self.session.commit()
        await self.session.refresh(education)

        await self._invalidate_cv_cache(cv_id)

        return education

    async def update(
        self,
        education_id: int,
        user_id: int,
        data: CVEducationUpdate,
    ) -> CVEducation:
        """Update an existing education entry."""

        await self.ownership.verify_education(education_id, user_id)

        education = await self._get_education(education_id)

        values = DataNormalizer.normalize_model(
            data,
            exclude_unset=True,
        )

        await self._ensure_unique(
            cv_id=education.cv_id,
            institution=values.get("institution", education.institution),
            degree=values.get("degree", education.degree),
            field_of_study=values.get(
                "field_of_study",
                education.field_of_study,
            ),
            start_date=values.get("start_date", education.start_date),
            exclude_id=education_id,
        )

        for field, value in values.items():
            setattr(education, field, value)

        await self.repository.update(education)
        await self.session.commit()
        await self.session.refresh(education)

        await self._invalidate_cv_cache(education.cv_id)

        return education

    async def delete(
        self,
        education_id: int,
        user_id: int,
    ) -> None:
        """Delete an existing education entry."""

        await self.ownership.verify_education(education_id, user_id)

        education = await self._get_education(education_id)
        cv_id = education.cv_id

        await self.repository.delete(education)
        await self.session.commit()

        await self._invalidate_cv_cache(cv_id)