from sqlalchemy import Column, ForeignKey
from sqlmodel import Field, SQLModel


class CVSkill(SQLModel, table=True):
    """Skill associated with a CV."""

    __tablename__ = "cv_skill"

    cv_id: int = Field(
        sa_column=Column(
            ForeignKey("cv.id", ondelete="CASCADE"),
            nullable=False,
            primary_key=True,
        ),
    )

    skill_id: int = Field(
        foreign_key="skill.id",
        primary_key=True,
    )

    level: str | None = Field(default=None, max_length=50)

    sort_order: int = 0