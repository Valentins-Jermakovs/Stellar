"""Dependency providers for API routers and application facades."""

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


# Authentication dependencies
# ---------------------------------------------------------------------

jwt_manager = JWTManager(
    secret_key=settings.JWT_SECRET_KEY,
    algorithm=settings.JWT_ALGORITHM,
)

jwt_auth = JWTAuth(jwt_manager=jwt_manager)


# CV dependencies
# ---------------------------------------------------------------------

def get_cv_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVFacade:
    """Provide a CV facade with database and cache dependencies."""

    return CVFacade(session=session, redis=redis)


def get_personal_info_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVPersonalInfoFacade:
    """Provide a personal information facade."""

    return CVPersonalInfoFacade(session=session, redis=redis)


def get_experience_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVExperienceFacade:
    """Provide an experience facade."""

    return CVExperienceFacade(session=session, redis=redis)


def get_education_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVEducationFacade:
    """Provide an education facade."""

    return CVEducationFacade(session=session, redis=redis)


# Skill dependencies
# ---------------------------------------------------------------------

def get_skill_facade(
    session: AsyncSession = Depends(get_session),
) -> SkillFacade:
    """Provide a skill catalog facade."""

    return SkillFacade(session)


def get_cv_skill_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVSkillFacade:
    """Provide a CV skill facade."""

    return CVSkillFacade(session=session, redis=redis)


# Project dependencies
# ---------------------------------------------------------------------

def get_project_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVProjectFacade:
    """Provide a project facade."""

    return CVProjectFacade(session=session, redis=redis)


# Language dependencies
# ---------------------------------------------------------------------

def get_language_facade(
    session: AsyncSession = Depends(get_session),
) -> LanguageFacade:
    """Provide a language catalog facade."""

    return LanguageFacade(session)


def get_cv_language_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVLanguageFacade:
    """Provide a CV language facade."""

    return CVLanguageFacade(session=session, redis=redis)


# Certification dependencies
# ---------------------------------------------------------------------

def get_certification_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> CVCertificationFacade:
    """Provide a certification facade."""

    return CVCertificationFacade(session=session, redis=redis)


# Document generation dependencies
# ---------------------------------------------------------------------

def get_generator_facade(
    session: AsyncSession = Depends(get_session),
) -> CVGeneratorFacade:
    """Provide a CV generator facade with the templates directory."""

    return CVGeneratorFacade(
        session=session,
        templates_path=TEMPLATES_DIR,
    )


# Statistics dependencies
# ---------------------------------------------------------------------

def get_statistics_facade(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> StatisticsFacade:
    """Provide a statistics facade."""

    return StatisticsFacade(session=session, redis=redis)