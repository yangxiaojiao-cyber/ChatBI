"""评价数据访问层。"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import Rating


class RatingRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_message(self, message_id: int) -> Optional[Rating]:
        result = await self.db.execute(
            select(Rating).where(Rating.message_id == message_id)
        )
        return result.scalar_one_or_none()

    async def create_or_update(self, message_id: int, rating: str) -> Rating:
        """创建或更新评价。"""
        existing = await self.get_by_message(message_id)
        if existing:
            existing.rating = rating
            await self.db.flush()
            await self.db.refresh(existing)
            return existing
        else:
            new_rating = Rating(message_id=message_id, rating=rating)
            self.db.add(new_rating)
            await self.db.flush()
            await self.db.refresh(new_rating)
            return new_rating
