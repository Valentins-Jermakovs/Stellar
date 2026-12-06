"""Schemas for assembling CV data into exportable documents."""

from pydantic import BaseModel

from .cv import (
    CVCertificationRead,
    CVEducationRead,
    CVExperienceRead,
    CVPersonalInfoRead,
    CVProjectRead,
)
from .template import CVTemplate


class CVDocumentSkill(BaseModel):
    """Skill information included in a CV document."""

    id: int
    name: str
    level: str | None
    sort_order: int


class CVDocumentLanguage(BaseModel):
    """Language information included in a CV document."""

    id: int
    name: str
    proficiency: str
    sort_order: int


class CVDocument(BaseModel):
    """Complete CV data prepared for document generation."""

    cv_id: int
    user_id: int
    title: str

    personal_info: CVPersonalInfoRead | None

    experience: list[CVExperienceRead]
    education: list[CVEducationRead]
    skills: list[CVDocumentSkill]
    projects: list[CVProjectRead]
    languages: list[CVDocumentLanguage]
    certifications: list[CVCertificationRead]

    template: CVTemplate