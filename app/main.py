"""Stellar application entry point and lifecycle configuration."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config.database import engine, init_db
from app.config.redis import close_redis, init_redis
from app.routers import main_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage database and Redis connections during application lifecycle."""

    try:
        await init_db()
        await init_redis()

        yield

    finally:
        try:
            await close_redis()
        finally:
            await engine.dispose()


app = FastAPI(
    title="Stellar",
    lifespan=lifespan,
)

app.include_router(main_router)