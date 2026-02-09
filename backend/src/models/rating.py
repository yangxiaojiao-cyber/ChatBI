"""评价相关的请求/响应模型。"""

from pydantic import BaseModel, Field


class RatingRequest(BaseModel):
    """评价请求。"""
    rating: str = Field(..., pattern="^(up|down)$", description="评价类型：up 或 down")


class RatingResponse(BaseModel):
    """评价响应。"""
    message_id: int
    rating: str
