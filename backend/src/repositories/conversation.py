"""会话数据访问层。"""

from typing import Optional

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import Conversation, Message, Rating


class ConversationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, conversation_id: int) -> Optional[Conversation]:
        result = await self.db.execute(
            select(Conversation).where(Conversation.id == conversation_id)
        )
        return result.scalar_one_or_none()

    async def list_by_user(self, user_id: int) -> list[Conversation]:
        result = await self.db.execute(
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
        )
        return list(result.scalars().all())

    async def create(self, user_id: int, title: str = "新对话") -> Conversation:
        conversation = Conversation(user_id=user_id, title=title)
        self.db.add(conversation)
        await self.db.flush()
        await self.db.refresh(conversation)
        return conversation

    async def update_title(self, conversation_id: int, title: str) -> None:
        await self.db.execute(
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(title=title)
        )
        await self.db.flush()

    async def touch(self, conversation_id: int) -> None:
        """更新会话的 updated_at 时间戳。"""
        from datetime import datetime
        await self.db.execute(
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(updated_at=datetime.utcnow())
        )
        await self.db.flush()

    async def delete_by_id(self, conversation_id: int) -> bool:
        """删除会话（级联删除消息和评价）。"""
        conv = await self.get_by_id(conversation_id)
        if conv is None:
            return False
        await self.db.delete(conv)
        await self.db.flush()
        return True
