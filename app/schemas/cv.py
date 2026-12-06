from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


# CV schemas
# ---------------------------------------------------------------------


class CVCreate(BaseModel):
    """Schema for creating a new CV."""

    title: str


class CVUpdate(BaseModel):
    """Schema for updating CV information."""

    title: str | None = None


class CVRead(BaseModel):
    """Schema for returning CV information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    created_at: datetime
    updated_at: datetime


# Personal information schemas
# ---------------------------------------------------------------------


class CVPersonalInfoCreate(BaseModel):
    """Schema for creating personal information in a CV."""

    first_name: str
    last_name: str

    headline: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None

    website: str | None = None
    linkedin: str | None = None
    github: str | None = None

    summary: str | None = None


class CVPersonalInfoUpdate(BaseModel):
    """Schema for updating personal information in a CV."""

    first_name: str | None = None
    last_name: str | None = None

    headline: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None

    website: str | None = None
    linkedin: str | None = None
    github: str | None = None

    summary: str | None = None


class CVPersonalInfoRead(BaseModel):
    """Schema for returning CV personal information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    cv_id: int
    first_name: str
    last_name: str

    headline: str | None
    email: str | None
    phone: str | None
    location: str | None

    website: str | None
    linkedin: str | None
    github: str | None

    summary: str | None


# Experience schemas
# ---------------------------------------------------------------------


class CVExperienceCreate(BaseModel):
    """Schema for adding work experience to a CV."""

    company: str
    position: str
    location: str | None = None

    start_date: date
    end_date: date | None = None
    is_current: bool = False

    description: str | None = None
    sort_order: int = 0


class CVExperienceUpdate(BaseModel):
    """Schema for updating a CV work experience entry."""

    company: str | None = None
    position: str | None = None
    location: str | None = None

    start_date: date | None = None
    end_date: date | None = None
    is_current: bool | None = None

    description: str | None = None
    sort_order: int | None = None


class CVExperienceRead(BaseModel):
    """Schema for returning a CV work experience entry."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    cv_id: int
    company: str
    position: str
    location: str | None

    start_date: date
    end_date: date | None
    is_current: bool

    description: str | None
    sort_order: int


# Education schemas
# ---------------------------------------------------------------------


class CVEducationCreate(BaseModel):
    """Schema for adding education to a CV."""

    institution: str
    degree: str | None = None
    field_of_study: str | None = None
    location: str | None = None

    start_date: date | None = None
    end_date: date | None = None

    description: str | None = None
    sort_order: int = 0


class CVEducationUpdate(BaseModel):
    """Schema for updating a CV education entry."""

    institution: str | None = None
    degree: str | None = None
    field_of_study: str | None = None
    location: str | None = None

    start_date: date | None = None
    end_date: date | None = None

    description: str | None = None
    sort_order: int | None = None


class CVEducationRead(BaseModel):
    """Schema for returning a CV education entry."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    cv_id: int
    institution: str
    degree: str | None
    field_of_study: str | None
    location: str | None

    start_date: date | None
    end_date: date | None

    description: str | None
    sort_order: int


# Skill schemas
# ---------------------------------------------------------------------


class SkillCreate(BaseModel):
    """Schema for creating a reusable skill."""

    name: str


class SkillRead(BaseModel):
    """Schema for returning a reusable skill."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class CVSkillCreate(BaseModel):
    """Schema for adding a skill to a CV."""

    skill_id: int
    level: str | None = None
    sort_order: int = 0


class CVSkillUpdate(BaseModel):
    """Schema for updating a CV skill association."""

    level: str | None = None
    sort_order: int | None = None


class CVSkillRead(BaseModel):
    """Schema for returning a CV skill association."""

    model_config = ConfigDict(from_attributes=True)

    cv_id: int
    skill_id: int
    level: str | None
    sort_order: int


# Project schemas
# ---------------------------------------------------------------------


class CVProjectCreate(BaseModel):
    """Schema for adding a project to a CV."""

    name: str
    description: str | None = None

    url: str | None = None
    github_url: str | None = None

    start_date: date | None = None
    end_date: date | None = None

    sort_order: int = 0


class CVProjectUpdate(BaseModel):
    """Schema for updating a CV project."""

    name: str | None = None
    description: str | None = None

    url: str | None = None
    github_url: str | None = None

    start_date: date | None = None
    end_date: date | None = None

    sort_order: int | None = None


class CVProjectRead(BaseModel):
    """Schema for returning a CV project."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    cv_id: int
    name: str
    description: str | None

    url: str | None
    github_url: str | None

    start_date: date | None
    end_date: date | None

    sort_order: int


# Language schemas
# ---------------------------------------------------------------------


class LanguageCreate(BaseModel):
    """Schema for creating a reusable language."""

    name: str


class LanguageRead(BaseModel):
    """Schema for returning a reusable language."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class CVLanguageCreate(BaseModel):
    """Schema for adding a language to a CV."""

    language_id: int
    proficiency: str
    sort_order: int = 0


class CVLanguageUpdate(BaseModel):
    """Schema for updating a CV language association."""

    proficiency: str | None = None
    sort_order: int | None = None


class CVLanguageRead(BaseModel):
    """Schema for returning a CV language association."""

    model_config = ConfigDict(from_attributes=True)

    cv_id: int
    language_id: int
    proficiency: str
    sort_order: int


# Certification schemas
# ---------------------------------------------------------------------


class CVCertificationCreate(BaseModel):
    """Schema for adding a certification to a CV."""

    name: str
    organization: str | None = None

    issue_date: date | None = None
    expiration_date: date | None = None

    credential_id: str | None = None
    credential_url: str | None = None

    sort_order: int = 0


class CVCertificationUpdate(BaseModel):
    """Schema for updating a CV certification."""

    name: str | None = None
    organization: str | None = None

    issue_date: date | None = None
    expiration_date: date | None = None

    credential_id: str | None = None
    credential_url: str | None = None

    sort_order: int | None = None


class CVCertificationRead(BaseModel):
    """Schema for returning a CV certification."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    cv_id: int
    name: str
    organization: str | None

    issue_date: date | None
    expiration_date: date | None

    credential_id: str | None
    credential_url: str | None

    sort_order: int


# CV detail schemas
# ---------------------------------------------------------------------


class CVSkillDetailRead(BaseModel):
    """Schema for returning detailed skill information in a CV."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    level: str | None
    sort_order: int


class CVLanguageDetailRead(BaseModel):
    """Schema for returning detailed language information in a CV."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    proficiency: str
    sort_order: int


class CVDetailRead(BaseModel):
    """Schema for returning a CV with all associated information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str

    created_at: datetime
    updated_at: datetime

    personal_info: CVPersonalInfoRead | None
    experience: list[CVExperienceRead]
    education: list[CVEducationRead]
    skills: list[CVSkillDetailRead]
    projects: list[CVProjectRead]
    languages: list[CVLanguageDetailRead]
    certifications: list[CVCertificationRead]


# CV pagination schemas
# ---------------------------------------------------------------------


class CVPageRead(BaseModel):
    """Schema for returning paginated CV results."""

    items: list[CVRead]
    total: int
    page: int
    page_size: int
    pages: int