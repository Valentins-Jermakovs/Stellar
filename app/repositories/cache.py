from redis.asyncio import Redis


class CacheRepository:
    """Repository providing Redis cache operations."""

    def __init__(self, redis: Redis):
        self.redis: Redis = redis

    async def get(self, key: str) -> str | None:
        """Retrieve a cached value."""

        return await self.redis.get(key)

    async def set(
        self,
        key: str,
        value: str,
        expire: int | None = None,
    ) -> None:
        """Store a value with an optional expiration."""

        await self.redis.set(key, value, ex=expire)

    async def delete(self, key: str) -> None:
        """Delete a cached value."""

        await self.redis.delete(key)

    async def delete_pattern(self, pattern: str) -> None:
        """Delete all keys matching a pattern."""

        keys = await self.redis.keys(pattern)

        if keys:
            await self.redis.delete(*keys)

    async def exists(self, key: str) -> bool:
        """Check whether a key exists."""

        return bool(await self.redis.exists(key))