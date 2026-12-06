"""API health and readiness endpoints for monitoring service availability."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text

from app.config.database import engine
from app.config.redis import get_redis
from app.routers.dependencies import jwt_auth


router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check(
    admin: dict = Depends(jwt_auth.require_roles(["admin"])),
) -> dict[str, str]:
    """Return the API health status for administrators."""

    return {"status": "ok"}


@router.get("/health/ready")
async def readiness_check(
    admin: dict = Depends(jwt_auth.require_roles(["admin"])),
) -> dict[str, str]:
    """Check database and Redis availability."""

    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable.",
        ) from None

    try:
        redis = await get_redis()
        await redis.ping()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Redis is unavailable.",
        ) from None

    return {
        "status": "ready",
        "database": "ok",
        "redis": "ok",
    }