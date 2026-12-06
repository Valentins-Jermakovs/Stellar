"""Database configuration and asynchronous session management."""

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlmodel import SQLModel

# Register application models in SQLModel metadata.
from app import models

from .settings import settings


DATABASE_URL = (
    f"postgresql+asyncpg://"
    f"{settings.POSTGRES_USER}:"
    f"{settings.POSTGRES_PASSWORD}@"
    f"{settings.POSTGRES_HOST}:"
    f"{settings.POSTGRES_PORT}/"
    f"{settings.POSTGRES_DB}"
)


engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)

# Keep object attributes accessible after commit.
async_session = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session():
    """Provide an asynchronous database session for FastAPI dependencies."""

    async with async_session() as session:
        yield session


async def init_db() -> None:
    """Create all tables registered in SQLModel metadata."""

    async with engine.begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)