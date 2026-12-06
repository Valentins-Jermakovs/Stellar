from fastapi import Depends
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_session
from app.config.paths import TEMPLATES_DIR
from app.config.redis import get_redis
from app.config.settings import settings
from app.facades import (
    CVCertificationFacade,
    CVEducationFacade,
    CVExperienceFacade,
    CVFacade,
    CVGeneratorFacade,
    CVLanguageFacade,
    CVPersonalInfoFacade,
    CVProjectFacade,
    CVSkillFacade,
    LanguageFacade,
    SkillFacade,
    StatisticsFacade,
)
from app.utils import JWTAuth, JWTManager


jwt_manager = JWTManager(
    secret_key=settings.JWT_SECRET_KEY,
    algorithm=settings.JWT_ALGORITHM,
)

jwt_auth = JWTAuth(jwt_manager=jwt_manager)


def get_cv_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVFacade:
    return CVFacade(session=session, redis=redis)


def get_personal_info_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVPersonalInfoFacade:
    return CVPersonalInfoFacade(session=session, redis=redis)


def get_experience_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVExperienceFacade:
    return CVExperienceFacade(session=session, redis=redis)


def get_education_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVEducationFacade:
    return CVEducationFacade(session=session, redis=redis)


def get_skill_facade(
    session: AsyncSession = Depends(get_session),
) -> SkillFacade:
    return SkillFacade(session)


def get_cv_skill_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVSkillFacade:
    return CVSkillFacade(session=session, redis=redis)


def get_project_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVProjectFacade:
    return CVProjectFacade(session=session, redis=redis)


def get_language_facade(
    session: AsyncSession = Depends(get_session),
) -> LanguageFacade:
    return LanguageFacade(session)


def get_cv_language_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVLanguageFacade:
    return CVLanguageFacade(session=session, redis=redis)


def get_certification_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVCertificationFacade:
    return CVCertificationFacade(session=session, redis=redis)


def get_generator_facade(
    session: AsyncSession = Depends(get_session),
) -> CVGeneratorFacade:
    return CVGeneratorFacade(
        session=session,
        templates_path=TEMPLATES_DIR,
    )


def get_statistics_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> StatisticsFacade:
    return StatisticsFacade(session=session, redis=redis)