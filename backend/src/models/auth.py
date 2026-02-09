"""认证相关的请求/响应模型。"""

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """登录请求。"""
    username: str = Field(..., min_length=1, max_length=50, description="用户名")


class LoginResponse(BaseModel):
    """登录响应。"""
    user_id: int
    username: str
    token: str
