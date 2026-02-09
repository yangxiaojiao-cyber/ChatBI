"""看板相关的响应模型。"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel


class ChartItem(BaseModel):
    """单个图表项。"""
    message_id: int
    title: str
    chart_data: dict[str, Any]
    created_at: datetime


class FileInfo(BaseModel):
    """文件信息。"""
    original_name: str
    file_size: int
    row_count: Optional[int] = None
    columns: Optional[list[str]] = None


class ConversationInfo(BaseModel):
    """会话简要信息。"""
    id: int
    title: str


class DashboardResponse(BaseModel):
    """看板响应。"""
    conversation: ConversationInfo
    file_info: Optional[FileInfo] = None
    charts: list[ChartItem]
