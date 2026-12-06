from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    """Return the current UTC time without timezone information."""

    return datetime.now(timezone.utc).replace(tzinfo=None)


class CV(SQLModel, table=True):
    """CV belonging to a user."""

    __tablename__ = "cv"

    id: int | None = Field(default=None, primary_key=True)

    user_id: int = Field(
        foreign_key="user.id",
        index=True,
    )

    title: str = Field(
        max_length=150,
        unique=True,
        index=True,
    )

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)