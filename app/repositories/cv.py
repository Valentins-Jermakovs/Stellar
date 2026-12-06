from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import func, select

from app.models import (
    CV,
    CVCertification,
    CVEducation,
    CVExperience,
    CVLanguage,
    CVPersonalInfo,
    CVProject,
    CVSkill,
    Language,
    Skill,
)

from .base import BaseRepository


class CVRepository(BaseRepository[CV]):
    """Repository for CV entities."""

    model = CV

    async def get_by_user_id(self, user_id: int) -> list[CV]:
        """Retrieve all CVs belonging to a user."""

        result = await self.session.execute(
            select(CV)
            .where(CV.user_id == user_id)
            .order_by(CV.updated_at.desc())
        )

        return list(result.scalars().all())

    async def get_by_title(self, title: str) -> CV | None:
        """Retrieve a CV by title."""

        result = await self.session.execute(
            select(CV).where(CV.title == title)
        )

        return result.scalar_one_or_none()

    async def get_by_id_for_user(
        self,
        cv_id: int,
        user_id: int,
    ) -> CV | None:
        """Retrieve a user's CV by ID."""

        result = await self.session.execute(
            select(CV).where(
                CV.id == cv_id,
                CV.user_id == user_id,
            )
        )

        return result.scalar_one_or_none()

    async def search_by_user(
        self,
        user_id: int,
        query: str | None,
        offset: int,
        limit: int,
    ) -> tuple[list[CV], int]:
        """Search a user's CVs and return the total count."""

        statement = select(CV).where(CV.user_id == user_id)
        count_statement = select(func.count()).select_from(CV).where(
            CV.user_id == user_id
        )

        if query:
            search_filter = CV.title.ilike(f"%{query}%")
            statement = statement.where(search_filter)
            count_statement = count_statement.where(search_filter)

        total_result = await self.session.execute(count_statement)
        total = total_result.scalar_one()

        result = await self.session.execute(
            statement
            .order_by(CV.updated_at.desc())
            .offset(offset)
            .limit(limit)
        )

        return list(result.scalars().all()), total


class CVPersonalInfoRepository(BaseRepository[CVPersonalInfo]):
    """Repository for CV personal information."""

    model = CVPersonalInfo

    async def get_by_cv_id(self, cv_id: int) -> CVPersonalInfo | None:
        """Retrieve personal information for a CV."""

        result = await self.session.execute(
            select(CVPersonalInfo).where(
                CVPersonalInfo.cv_id == cv_id
            )
        )

        return result.scalar_one_or_none()


class CVExperienceRepository(BaseRepository[CVExperience]):
    """Repository for CV experience entries."""

    model = CVExperience

    async def get_by_cv_id(self, cv_id: int) -> list[CVExperience]:
        """Retrieve all experience entries for a CV."""

        result = await self.session.execute(
            select(CVExperience)
            .where(CVExperience.cv_id == cv_id)
            .order_by(CVExperience.sort_order)
        )

        return list(result.scalars().all())

    async def get_duplicate(
        self,
        cv_id: int,
        company: str,
        position: str,
        start_date: date,
        exclude_id: int | None = None,
    ) -> CVExperience | None:
        """Find a duplicate experience entry."""

        statement = select(CVExperience).where(
            CVExperience.cv_id == cv_id,
            CVExperience.company == company,
            CVExperience.position == position,
            CVExperience.start_date == start_date,
        )

        if exclude_id is not None:
            statement = statement.where(CVExperience.id != exclude_id)

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()


class CVEducationRepository(BaseRepository[CVEducation]):
    """Repository for CV education entries."""

    model = CVEducation

    async def get_by_cv_id(self, cv_id: int) -> list[CVEducation]:
        """Retrieve all education entries for a CV."""

        result = await self.session.execute(
            select(CVEducation)
            .where(CVEducation.cv_id == cv_id)
            .order_by(CVEducation.sort_order)
        )

        return list(result.scalars().all())

    async def get_duplicate(
        self,
        cv_id: int,
        institution: str,
        degree: str | None,
        field_of_study: str | None,
        start_date: date | None,
        exclude_id: int | None = None,
    ) -> CVEducation | None:
        """Find a duplicate education entry."""

        statement = select(CVEducation).where(
            CVEducation.cv_id == cv_id,
            CVEducation.institution == institution,
            CVEducation.degree == degree,
            CVEducation.field_of_study == field_of_study,
            CVEducation.start_date == start_date,
        )

        if exclude_id is not None:
            statement = statement.where(CVEducation.id != exclude_id)

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()


class SkillRepository(BaseRepository[Skill]):
    """Repository for reusable skills."""

    model = Skill

    async def get_by_name(self, name: str) -> Skill | None:
        """Retrieve a skill by name."""

        result = await self.session.execute(
            select(Skill).where(Skill.name == name)
        )

        return result.scalar_one_or_none()

    async def search(
        self,
        query: str | None = None,
        limit: int = 10,
    ) -> list[Skill]:
        """Search skills by name."""

        statement = select(Skill).order_by(Skill.name).limit(limit)

        if query:
            statement = statement.where(
                Skill.name.ilike(f"%{query}%")
            )

        result = await self.session.execute(statement)

        return list(result.scalars().all())


class CVSkillRepository:
    """Repository for CV-to-skill associations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, cv_skill: CVSkill) -> CVSkill:
        """Create a CV-to-skill association."""

        self.session.add(cv_skill)
        await self.session.flush()

        return cv_skill

    async def get(
        self,
        cv_id: int,
        skill_id: int,
    ) -> CVSkill | None:
        """Retrieve a CV-to-skill association."""

        result = await self.session.execute(
            select(CVSkill).where(
                CVSkill.cv_id == cv_id,
                CVSkill.skill_id == skill_id,
            )
        )

        return result.scalar_one_or_none()

    async def get_by_cv_id(self, cv_id: int) -> list[CVSkill]:
        """Retrieve all skill associations for a CV."""

        result = await self.session.execute(
            select(CVSkill)
            .where(CVSkill.cv_id == cv_id)
            .order_by(CVSkill.sort_order)
        )

        return list(result.scalars().all())

    async def get_with_skills(
        self,
        cv_id: int,
    ) -> list[tuple[CVSkill, Skill]]:
        """Retrieve skill associations with their corresponding skills."""

        result = await self.session.execute(
            select(CVSkill, Skill)
            .join(Skill, Skill.id == CVSkill.skill_id)
            .where(CVSkill.cv_id == cv_id)
            .order_by(CVSkill.sort_order)
        )

        return list(result.all())

    async def update(self, cv_skill: CVSkill) -> CVSkill:
        """Flush changes to a CV-to-skill association."""

        await self.session.flush()

        return cv_skill

    async def delete(self, cv_skill: CVSkill) -> None:
        """Delete a CV-to-skill association."""

        await self.session.delete(cv_skill)
        await self.session.flush()


class CVProjectRepository(BaseRepository[CVProject]):
    """Repository for CV project entries."""

    model = CVProject

    async def get_by_cv_id(self, cv_id: int) -> list[CVProject]:
        """Retrieve all projects associated with a CV."""

        result = await self.session.execute(
            select(CVProject)
            .where(CVProject.cv_id == cv_id)
            .order_by(CVProject.sort_order)
        )

        return list(result.scalars().all())

    async def get_duplicate(
        self,
        cv_id: int,
        name: str,
        exclude_id: int | None = None,
    ) -> CVProject | None:
        """Find a duplicate project in a CV."""

        statement = select(CVProject).where(
            CVProject.cv_id == cv_id,
            CVProject.name == name,
        )

        if exclude_id is not None:
            statement = statement.where(CVProject.id != exclude_id)

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()


class LanguageRepository(BaseRepository[Language]):
    """Repository for reusable languages."""

    model = Language

    async def get_by_name(self, name: str) -> Language | None:
        """Retrieve a language by name."""

        result = await self.session.execute(
            select(Language).where(Language.name == name)
        )

        return result.scalar_one_or_none()

    async def search(
        self,
        query: str | None = None,
        limit: int = 10,
    ) -> list[Language]:
        """Search languages by name."""

        statement = select(Language).order_by(Language.name).limit(limit)

        if query:
            statement = statement.where(
                Language.name.ilike(f"%{query}%")
            )

        result = await self.session.execute(statement)

        return list(result.scalars().all())


class CVLanguageRepository:
    """Repository for CV-to-language associations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, cv_language: CVLanguage) -> CVLanguage:
        """Create a CV-to-language association."""

        self.session.add(cv_language)
        await self.session.flush()

        return cv_language

    async def get(
        self,
        cv_id: int,
        language_id: int,
    ) -> CVLanguage | None:
        """Retrieve a CV-to-language association."""

        result = await self.session.execute(
            select(CVLanguage).where(
                CVLanguage.cv_id == cv_id,
                CVLanguage.language_id == language_id,
            )
        )

        return result.scalar_one_or_none()

    async def get_by_cv_id(self, cv_id: int) -> list[CVLanguage]:
        """Retrieve all language associations for a CV."""

        result = await self.session.execute(
            select(CVLanguage)
            .where(CVLanguage.cv_id == cv_id)
            .order_by(CVLanguage.sort_order)
        )

        return list(result.scalars().all())

    async def get_with_languages(
        self,
        cv_id: int,
    ) -> list[tuple[CVLanguage, Language]]:
        """Retrieve language associations with their corresponding languages."""

        result = await self.session.execute(
            select(CVLanguage, Language)
            .join(Language, Language.id == CVLanguage.language_id)
            .where(CVLanguage.cv_id == cv_id)
            .order_by(CVLanguage.sort_order)
        )

        return list(result.all())

    async def update(self, cv_language: CVLanguage) -> CVLanguage:
        """Flush changes to a CV-to-language association."""

        await self.session.flush()

        return cv_language

    async def delete(self, cv_language: CVLanguage) -> None:
        """Delete a CV-to-language association."""

        await self.session.delete(cv_language)
        await self.session.flush()


class CVCertificationRepository(BaseRepository[CVCertification]):
    """Repository for CV certification entries."""

    model = CVCertification

    async def get_by_cv_id(self, cv_id: int) -> list[CVCertification]:
        """Retrieve all certifications associated with a CV."""

        result = await self.session.execute(
            select(CVCertification)
            .where(CVCertification.cv_id == cv_id)
            .order_by(CVCertification.sort_order)
        )

        return list(result.scalars().all())

    async def get_duplicate(
        self,
        cv_id: int,
        name: str,
        exclude_id: int | None = None,
    ) -> CVCertification | None:
        """Find a duplicate certification in a CV."""

        statement = select(CVCertification).where(
            CVCertification.cv_id == cv_id,
            CVCertification.name == name,
        )

        if exclude_id is not None:
            statement = statement.where(
                CVCertification.id != exclude_id
            )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()