"""Redis client configuration and connection lifecycle management."""

from redis.asyncio import Redis

from app.config.settings import settings


redis: Redis | None = None


async def init_redis() -> None:
    """Initialize Redis and verify the connection."""

    global redis

    # Reuse the existing client if the connection is alive.
    if redis is not None:
        try:
            await redis.ping()
            return
        except Exception:
            await redis.aclose()
            redis = None

    client = Redis(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        db=settings.REDIS_DB,
        password=settings.REDIS_PASSWORD or None,
        decode_responses=True,
    )

    try:
        await client.ping()
    except Exception:
        await client.aclose()
        raise

    redis = client


async def get_redis() -> Redis:
    """Return the initialized Redis client."""

    if redis is None:
        raise RuntimeError("Redis has not been initialized.")

    return redis


async def close_redis() -> None:
    """Close the Redis connection and release the client."""

    global redis

    client = redis
    redis = None

    if client is not None:
        await client.aclose()