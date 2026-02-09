"""消息数据访问层。"""

from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import Message, Rating, FileRecord


class MessageRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, message_id: int) -> Optional[Message]:
        result = await self.db.execute(
            select(Message)
            .options(selectinload(Message.rating), selectinload(Message.files))
            .where(Message.id == message_id)
        )
        return result.scalar_one_or_none()

    async def list_by_conversation(self, conversation_id: int) -> list[Message]:
        result = await self.db.execute(
            select(Message)
            .options(selectinload(Message.rating), selectinload(Message.files))
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())
        )
        return list(result.scalars().all())

    async def create(
        self,
        conversation_id: int,
        role: str,
        content: str,
        chart_data: Optional[list[dict[str, Any]]] = None,
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            chart_data=chart_data,
        )
        self.db.add(message)
        await self.db.flush()
        await self.db.refresh(message)
        return message

    async def list_with_charts(self, conversation_id: int) -> list[Message]:
        """获取会话中所有包含图表数据的消息。"""
        result = await self.db.execute(
            select(Message)
            .where(
                Message.conversation_id == conversation_id,
                Message.chart_data.isnot(None),
                Message.role == "assistant",
            )
            .order_by(Message.created_at.asc())
        )
        return list(result.scalars().all())
