from datetime import date

from sqlalchemy import Column, ForeignKey, UniqueConstraint
from sqlmodel import Field, SQLModel


class CVCertification(SQLModel, table=True):
    """Certification included in a CV."""

    __tablename__ = "cv_certification"
    __table_args__ = (
        UniqueConstraint("cv_id", "name", name="uq_cv_certification"),
    )

    id: int | None = Field(default=None, primary_key=True)

    cv_id: int = Field(
        sa_column=Column(
            ForeignKey("cv.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
    )

    name: str = Field(max_length=250)
    organization: str | None = Field(default=None, max_length=250)

    issue_date: date | None = None
    expiration_date: date | None = None

    credential_id: str | None = Field(default=None, max_length=150)
    credential_url: str | None = Field(default=None, max_length=500)

    sort_order: int = 0