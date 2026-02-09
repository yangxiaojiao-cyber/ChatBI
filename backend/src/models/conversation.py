"""会话相关的请求/响应模型。"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ConversationCreate(BaseModel):
    """创建会话请求。"""
    title: Optional[str] = Field(default="新对话", max_length=100)


class ConversationResponse(BaseModel):
    """会话响应。"""
    id: int
    title: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ConversationListResponse(BaseModel):
    """会话列表响应。"""
    conversations: list[ConversationResponse]
