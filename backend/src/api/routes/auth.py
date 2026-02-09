"""认证路由。"""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from pycore.api import APIRouter, success_response, error_response
from src.db.session import get_db
from src.models.auth import LoginRequest, LoginResponse
from src.repositories.user import UserRepository
from src.api.deps import create_token

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/login")
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """用户登录（输入用户名即可，无需密码）。"""
    if not request.username.strip():
        resp, _ = error_response("用户名不能为空", "VALIDATION_ERROR", 400)
        return resp

    repo = UserRepository(db)
    user = await repo.get_or_create(request.username.strip())

    token = create_token(user.id, user.username)

    return success_response(
        data=LoginResponse(
            user_id=user.id,
            username=user.username,
            token=token,
        ).model_dump(),
        message="登录成功",
    )
