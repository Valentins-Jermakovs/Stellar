from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    """Return the current UTC time without timezone information."""

    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(SQLModel, table=True):
    """Local reference to an authenticated user."""

    __tablename__ = "user"

    id: int = Field(primary_key=True)

    created_at: datetime = Field(default_factory=utc_now)