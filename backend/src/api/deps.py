"""依赖注入。"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import get_db
from src.repositories.user import UserRepository

# 使用可选的 Bearer token（允许不携带 token 的请求到达路由再处理）
security = HTTPBearer(auto_error=True)

# JWT 配置（从 main.py 中设置）
JWT_SECRET = "chatbi-secret-key-change-me-in-production"
JWT_ALGORITHM = "HS256"


def set_jwt_secret(secret: str):
    """设置 JWT 密钥（由 main.py 在启动时调用）。"""
    global JWT_SECRET
    JWT_SECRET = secret


def create_token(user_id: int, username: str) -> str:
    """生成 JWT Token。"""
    payload = {"sub": str(user_id), "username": username}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
):
    """从 JWT Token 解析当前用户。"""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="无效的 Token")
    except JWTError:
        raise HTTPException(status_code=401, detail="无效的 Token")

    repo = UserRepository(db)
    user = await repo.get_by_id(int(user_id))
    if user is None:
        raise HTTPException(status_code=401, detail="用户不存在")
    return user
