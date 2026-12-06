"""Service for managing CV certifications."""

from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CVCertification
from app.repositories import (
    CacheRepository,
    CVCertificationRepository,
)
from app.schemas import (
    CVCertificationCreate,
    CVCertificationUpdate,
)
from app.utils import DataNormalizer

from .ownership import CVOwnershipService


class CVCertificationService:
    """Manage certifications associated with CVs."""

    def __init__(self, session: AsyncSession, redis: Redis):
        self.session = session
        self.repository = CVCertificationRepository(session)
        self.ownership = CVOwnershipService(session)
        self.cache = CacheRepository(redis)

    async def _invalidate_cv_cache(self, cv_id: int) -> None:
        """Invalidate the cached CV details."""

        await self.cache.delete(f"cv:{cv_id}:detail")

    async def _get_certification(
        self,
        certification_id: int,
    ) -> CVCertification:
        """Retrieve a certification or raise a 404 error."""

        certification = await self.repository.get_by_id(certification_id)

        if certification is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Certification not found",
            )

        return certification

    async def _ensure_unique_name(
        self,
        cv_id: int,
        name: str,
        exclude_id: int | None = None,
    ) -> None:
        """Ensure that a certification name is unique within a CV."""

        existing = await self.repository.get_duplicate(
            cv_id=cv_id,
            name=name,
            exclude_id=exclude_id,
        )

        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This certification already exists",
            )

    async def create(
        self,
        cv_id: int,
        user_id: int,
        data: CVCertificationCreate,
    ) -> CVCertification:
        """Create a certification for a CV."""

        await self.ownership.verify_cv(cv_id, user_id)

        values = DataNormalizer.normalize_model(data)

        await self._ensure_unique_name(cv_id, values["name"])

        certification = CVCertification(cv_id=cv_id, **values)

        await self.repository.create(certification)

        await self.session.commit()
        await self.session.refresh(certification)

        await self._invalidate_cv_cache(cv_id)

        return certification

    async def update(
        self,
        certification_id: int,
        user_id: int,
        data: CVCertificationUpdate,
    ) -> CVCertification:
        """Update an existing certification."""

        certification = await self._get_certification(certification_id)

        await self.ownership.verify_certification(
            certification_id,
            user_id,
        )

        values = DataNormalizer.normalize_model(
            data,
            exclude_unset=True,
        )

        await self._ensure_unique_name(
            cv_id=certification.cv_id,
            name=values.get("name", certification.name),
            exclude_id=certification_id,
        )

        for field, value in values.items():
            setattr(certification, field, value)

        await self.repository.update(certification)

        await self.session.commit()
        await self.session.refresh(certification)

        await self._invalidate_cv_cache(certification.cv_id)

        return certification

    async def delete(
        self,
        certification_id: int,
        user_id: int,
    ) -> None:
        """Delete an existing certification."""

        certification = await self._get_certification(certification_id)

        await self.ownership.verify_certification(
            certification_id,
            user_id,
        )

        cv_id = certification.cv_id

        await self.repository.delete(certification)
        await self.session.commit()

        await self._invalidate_cv_cache(cv_id)