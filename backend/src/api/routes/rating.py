"""评价路由。"""

from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from pycore.api import APIRouter, success_response
from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.models.rating import RatingRequest, RatingResponse
from src.repositories.message import MessageRepository
from src.repositories.rating import RatingRepository

router = APIRouter(prefix="/api/messages", tags=["评价"])


@router.post("/{message_id}/rating")
async def rate_message(
    message_id: int,
    request: RatingRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """对消息进行评价（点赞/点踩）。"""
    # 验证消息存在且为 assistant 消息
    msg_repo = MessageRepository(db)
    message = await msg_repo.get_by_id(message_id)

    if not message:
        raise HTTPException(status_code=404, detail="消息不存在")
    if message.role != "assistant":
        raise HTTPException(status_code=400, detail="只能对 AI 回复进行评价")

    # 创建或更新评价
    rating_repo = RatingRepository(db)
    rating = await rating_repo.create_or_update(message_id, request.rating)

    return success_response(
        data=RatingResponse(
            message_id=rating.message_id,
            rating=rating.rating,
        ).model_dump(),
        message="评价成功",
    )
