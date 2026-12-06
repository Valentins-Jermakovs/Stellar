from enum import StrEnum

from pydantic import BaseModel


class CVTemplate(StrEnum):
    """Available CV document templates."""

    CLASSIC = "classic"
    MODERN = "modern"
    MINIMAL = "minimal"
    EXECUTIVE = "executive"
    EDITORIAL = "editorial"
    TIMELINE = "timeline"


class CVLocale(StrEnum):
    """Supported languages for CV document generation."""

    ENGLISH = "en"
    RUSSIAN = "ru"
    LATVIAN = "lv"


class CVGenerateRequest(BaseModel):
    """Request schema for generating a CV document."""

    template: CVTemplate
    language: CVLocale = CVLocale.ENGLISH