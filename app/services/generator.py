"""Service for rendering CV templates and generating PDF documents."""

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from weasyprint import HTML

from app.schemas import CVDocument, CVLocale, CVTemplate
from app.utils import (
    TRANSLATIONS,
    format_full_date,
    format_month_year,
    format_year,
)


class CVGeneratorService:
    """Generate PDF documents from CV templates using Jinja2 and WeasyPrint."""

    def __init__(self, templates_path: Path):
        """Initialize the template environment and register date filters."""

        self.templates_path = templates_path
        self.environment = Environment(
            loader=FileSystemLoader(templates_path),
            autoescape=True,
        )

        self.environment.filters.update({
            "full_date": format_full_date,
            "month_year": format_month_year,
            "year": format_year,
        })

    def _get_template_path(self, template: CVTemplate) -> str:
        """Build the path to the selected CV template."""

        return f"{template.value}/template.html"

    def generate(
        self,
        document: CVDocument,
        template: CVTemplate,
        language: CVLocale,
    ) -> bytes:
        """Render a CV template and convert it into a PDF document."""

        try:
            jinja_template = self.environment.get_template(
                self._get_template_path(template)
            )
        except TemplateNotFound as exc:
            raise ValueError(
                f"Template not found: {template.value}"
            ) from exc

        translations = TRANSLATIONS.get(language.value)

        if translations is None:
            raise ValueError(
                f"Translations not found: {language.value}"
            )

        html = jinja_template.render(
            cv=document,
            language=language.value,
            translations=translations,
        )

        return HTML(
            string=html,
            base_url=str(self.templates_path / template.value),
        ).write_pdf()