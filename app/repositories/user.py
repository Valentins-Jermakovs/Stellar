from sqlmodel import select

from app.models import User

from .base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for user entities."""

    model = User

    async def get_by_id(self, user_id: int) -> User | None:
        """Retrieve a user by ID."""

        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )

        return result.scalar_one_or_none()