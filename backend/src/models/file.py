"""文件相关的请求/响应模型。"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class DataSummary(BaseModel):
    """数据摘要。"""
    row_count: int
    columns: list[str]
    column_types: dict[str, str]
    sample_data: list[list[Any]]
    statistics: dict[str, dict[str, Any]]


class FileUploadResponse(BaseModel):
    """文件上传响应。"""
    file_id: int
    original_name: str
    file_size: int
    file_type: str
    data_summary: Optional[DataSummary] = None


class FileInfoResponse(BaseModel):
    """文件信息响应。"""
    id: int
    original_name: str
    file_size: int
    file_type: str
    created_at: datetime

    class Config:
        from_attributes = True
