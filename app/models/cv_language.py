from sqlalchemy import Column, ForeignKey
from sqlmodel import Field, SQLModel


class CVLanguage(SQLModel, table=True):
    """Language associated with a CV."""

    __tablename__ = "cv_language"

    cv_id: int = Field(
        sa_column=Column(
            ForeignKey("cv.id", ondelete="CASCADE"),
            nullable=False,
            primary_key=True,
        ),
    )

    language_id: int = Field(
        foreign_key="language.id",
        primary_key=True,
    )

    proficiency: str = Field(max_length=50)

    sort_order: int = 0