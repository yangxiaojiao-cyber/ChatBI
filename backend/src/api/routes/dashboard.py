"""看板路由。"""

from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from pycore.api import APIRouter, success_response
from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.repositories.conversation import ConversationRepository
from src.repositories.file import FileRepository
from src.repositories.message import MessageRepository
from src.services.dashboard import DashboardService

router = APIRouter(prefix="/api/dashboard", tags=["看板"])


@router.get("/{conversation_id}")
async def get_dashboard(
    conversation_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取指定会话的看板数据。"""
    # 验证会话归属
    conv_repo = ConversationRepository(db)
    conversation = await conv_repo.get_by_id(conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="会话不存在")
    if conversation.user_id != user.id:
        raise HTTPException(status_code=403, detail="无权访问此会话")

    msg_repo = MessageRepository(db)
    file_repo = FileRepository(db)

    service = DashboardService()
    try:
        data = await service.get_dashboard_data(
            conversation_id=conversation_id,
            conversation_repo=conv_repo,
            message_repo=msg_repo,
            file_repo=file_repo,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return success_response(data=data)
