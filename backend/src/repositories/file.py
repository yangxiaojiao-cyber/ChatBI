"""文件记录数据访问层。"""

from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import FileRecord


class FileRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, file_id: int) -> Optional[FileRecord]:
        result = await self.db.execute(
            select(FileRecord).where(FileRecord.id == file_id)
        )
        return result.scalar_one_or_none()

    async def get_by_conversation(self, conversation_id: int) -> list[FileRecord]:
        result = await self.db.execute(
            select(FileRecord)
            .where(FileRecord.conversation_id == conversation_id)
            .order_by(FileRecord.created_at.desc())
        )
        return list(result.scalars().all())

    async def create(
        self,
        conversation_id: int,
        original_name: str,
        stored_path: str,
        file_size: int,
        file_type: str,
        data_summary: Optional[dict[str, Any]] = None,
        message_id: Optional[int] = None,
    ) -> FileRecord:
        file_record = FileRecord(
            conversation_id=conversation_id,
            message_id=message_id,
            original_name=original_name,
            stored_path=stored_path,
            file_size=file_size,
            file_type=file_type,
            data_summary=data_summary,
        )
        self.db.add(file_record)
        await self.db.flush()
        await self.db.refresh(file_record)
        return file_record

    async def update_message_id(self, file_id: int, message_id: int) -> None:
        file_record = await self.get_by_id(file_id)
        if file_record:
            file_record.message_id = message_id
            await self.db.flush()
