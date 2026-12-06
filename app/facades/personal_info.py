"""Facade for CV personal information operations."""

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CVPersonalInfo
from app.schemas import (
    CVPersonalInfoCreate,
    CVPersonalInfoUpdate,
)
from app.services import CVPersonalInfoService


class CVPersonalInfoFacade:
    """Provide an interface for CV personal information operations."""

    def __init__(
        self,
        session: AsyncSession,
        redis: Redis,
    ):
        self.service = CVPersonalInfoService(
            session=session,
            redis=redis,
        )

    async def create(
        self,
        cv_id: int,
        user_id: int,
        data: CVPersonalInfoCreate,
    ) -> CVPersonalInfo:
        """Create personal information for a CV."""

        return await self.service.create(
            cv_id=cv_id,
            user_id=user_id,
            data=data,
        )

    async def update(
        self,
        cv_id: int,
        user_id: int,
        data: CVPersonalInfoUpdate,
    ) -> CVPersonalInfo:
        """Update personal information for a CV."""

        return await self.service.update(
            cv_id=cv_id,
            user_id=user_id,
            data=data,
        )

    async def delete(
        self,
        cv_id: int,
        user_id: int,
    ) -> None:
        """Delete personal information from a CV."""

        await self.service.delete(
            cv_id=cv_id,
            user_id=user_id,
        )