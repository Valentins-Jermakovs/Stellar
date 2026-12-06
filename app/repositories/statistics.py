from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import func, select

from app.models import (
    CV,
    CVCertification,
    CVEducation,
    CVExperience,
    CVLanguage,
    CVProject,
    CVSkill,
)


class StatisticsRepository:
    """Repository for CV statistics."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_statistics(self, user_id: int) -> dict[str, int]:
        """Retrieve aggregated statistics for a user's CVs."""

        total_cvs = (
            select(func.count(CV.id))
            .where(CV.user_id == user_id)
            .scalar_subquery()
        )

        total_experience = (
            select(func.count(CVExperience.id))
            .join(CV, CV.id == CVExperience.cv_id)
            .where(CV.user_id == user_id)
            .scalar_subquery()
        )

        total_education = (
            select(func.count(CVEducation.id))
            .join(CV, CV.id == CVEducation.cv_id)
            .where(CV.user_id == user_id)
            .scalar_subquery()
        )

        total_projects = (
            select(func.count(CVProject.id))
            .join(CV, CV.id == CVProject.cv_id)
            .where(CV.user_id == user_id)
            .scalar_subquery()
        )

        total_skills = (
            select(func.count(CVSkill.skill_id))
            .join(CV, CV.id == CVSkill.cv_id)
            .where(CV.user_id == user_id)
            .scalar_subquery()
        )

        total_languages = (
            select(func.count(CVLanguage.language_id))
            .join(CV, CV.id == CVLanguage.cv_id)
            .where(CV.user_id == user_id)
            .scalar_subquery()
        )

        total_certifications = (
            select(func.count(CVCertification.id))
            .join(CV, CV.id == CVCertification.cv_id)
            .where(CV.user_id == user_id)
            .scalar_subquery()
        )

        result = await self.session.execute(
            select(
                total_cvs.label("total_cvs"),
                total_experience.label("total_experience"),
                total_education.label("total_education"),
                total_projects.label("total_projects"),
                total_skills.label("total_skills"),
                total_languages.label("total_languages"),
                total_certifications.label("total_certifications"),
            )
        )

        return dict(result.one()._mapping)