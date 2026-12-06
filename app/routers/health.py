from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text

from app.config.database import engine
from app.config.redis import get_redis
from app.routers.dependencies import jwt_auth


router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check(
    admin: dict = Depends(jwt_auth.require_roles(["admin"])),
) -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ready")
async def readiness_check(
    admin: dict = Depends(jwt_auth.require_roles(["admin"])),
) -> dict[str, str]:
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable.",
        ) from None

    try:
        redis = await get_redis()
        await redis.ping()
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Redis is unavailable.",
        ) from None

    return {
        "status": "ready",
        "database": "ok",
        "redis": "ok",
    }