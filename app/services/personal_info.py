"""Service for managing personal information associated with CVs."""

from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CVPersonalInfo
from app.repositories import CacheRepository, CVPersonalInfoRepository
from app.schemas import CVPersonalInfoCreate, CVPersonalInfoUpdate
from app.utils import DataNormalizer

from .ownership import CVOwnershipService


class CVPersonalInfoService:
    """Handle personal information associated with CVs."""

    def __init__(self, session: AsyncSession, redis: Redis):
        self.session = session
        self.repository = CVPersonalInfoRepository(session)
        self.ownership = CVOwnershipService(session)
        self.cache = CacheRepository(redis)

    async def _invalidate_cv_cache(self, cv_id: int) -> None:
        """Invalidate cached CV details."""

        await self.cache.delete(f"cv:{cv_id}:detail")

    async def _get_personal_info(self, cv_id: int) -> CVPersonalInfo:
        """Retrieve personal information or raise a 404 error."""

        personal_info = await self.repository.get_by_cv_id(cv_id)

        if personal_info is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Personal information not found",
            )

        return personal_info

    async def create(
        self,
        cv_id: int,
        user_id: int,
        data: CVPersonalInfoCreate,
    ) -> CVPersonalInfo:
        """Create personal information for a CV."""

        await self.ownership.verify_cv(cv_id, user_id)

        existing = await self.repository.get_by_cv_id(cv_id)

        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Personal information already exists",
            )

        values = DataNormalizer.normalize_model(data)
        personal_info = CVPersonalInfo(cv_id=cv_id, **values)

        await self.repository.create(personal_info)
        await self.session.commit()
        await self.session.refresh(personal_info)

        await self._invalidate_cv_cache(cv_id)

        return personal_info

    async def update(
        self,
        cv_id: int,
        user_id: int,
        data: CVPersonalInfoUpdate,
    ) -> CVPersonalInfo:
        """Update personal information associated with a CV."""

        await self.ownership.verify_cv(cv_id, user_id)

        personal_info = await self._get_personal_info(cv_id)

        values = DataNormalizer.normalize_model(
            data,
            exclude_unset=True,
        )

        for field, value in values.items():
            setattr(personal_info, field, value)

        await self.repository.update(personal_info)
        await self.session.commit()
        await self.session.refresh(personal_info)

        await self._invalidate_cv_cache(cv_id)

        return personal_info

    async def delete(self, cv_id: int, user_id: int) -> None:
        """Delete personal information from a CV."""

        await self.ownership.verify_cv(cv_id, user_id)

        personal_info = await self._get_personal_info(cv_id)

        await self.repository.delete(personal_info)
        await self.session.commit()

        await self._invalidate_cv_cache(cv_id)