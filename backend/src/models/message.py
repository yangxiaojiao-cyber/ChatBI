"""消息相关的请求/响应模型。"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class MessageCreate(BaseModel):
    """发送消息请求。"""
    content: str = Field(..., min_length=1, description="消息内容")
    file_id: Optional[int] = Field(default=None, description="关联文件 ID")


class MessageResponse(BaseModel):
    """消息响应。"""
    id: int
    conversation_id: int
    role: str
    content: str
    chart_data: Optional[list[dict[str, Any]]] = None
    rating: Optional[str] = None  # "up" | "down" | None
    file_info: Optional[dict[str, Any]] = None  # 关联的文件信息
    created_at: datetime

    class Config:
        from_attributes = True


class ChatResponse(BaseModel):
    """聊天响应（包含用户消息和 AI 回复）。"""
    user_message: MessageResponse
    assistant_message: MessageResponse
