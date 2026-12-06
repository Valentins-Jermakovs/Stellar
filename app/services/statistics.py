"""Service for retrieving and caching CV statistics."""

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories import CacheRepository, StatisticsRepository
from app.schemas import CVStatistics


class StatisticsService:
    """Handle CV statistics and Redis caching."""

    CACHE_EXPIRE = 60

    def __init__(self, session: AsyncSession, redis: Redis):
        self.repository = StatisticsRepository(session)
        self.cache = CacheRepository(redis)

    def _get_cache_key(self, user_id: int) -> str:
        """Build the cache key for user statistics."""

        return f"statistics:user:{user_id}"

    async def get_user_statistics(self, user_id: int) -> CVStatistics:
        """Retrieve user statistics from cache or database."""

        cache_key = self._get_cache_key(user_id)
        cached = await self.cache.get(cache_key)

        if cached is not None:
            return CVStatistics.model_validate_json(cached)

        statistics = await self.repository.get_user_statistics(user_id)
        result = CVStatistics.model_validate(statistics)

        await self.cache.set(
            cache_key,
            result.model_dump_json(),
            expire=self.CACHE_EXPIRE,
        )

        return result