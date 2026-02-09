"""消息路由。"""

from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from pycore.api import APIRouter, success_response
from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.models.message import MessageCreate, MessageResponse, ChatResponse
from src.repositories.conversation import ConversationRepository
from src.repositories.file import FileRepository
from src.repositories.message import MessageRepository
from src.services.chat import ChatService
from src.services.file import FileService

router = APIRouter(prefix="/api/conversations", tags=["消息"])

# 全局服务实例（在 main.py 中注入）
_chat_service: ChatService = None
_file_service: FileService = None


def set_chat_service(service: ChatService):
    global _chat_service
    _chat_service = service


def set_file_service(service: FileService):
    global _file_service
    _file_service = service


def _format_message(msg, rating_value=None, file_info=None) -> dict:
    """格式化消息响应。"""
    # 获取评价
    r = rating_value
    if r is None and hasattr(msg, "rating") and msg.rating:
        r = msg.rating.rating if msg.rating else None

    # 获取文件信息
    fi = file_info
    if fi is None and hasattr(msg, "files") and msg.files:
        f = msg.files[0]
        fi = {
            "id": f.id,
            "original_name": f.original_name,
            "file_size": f.file_size,
            "file_type": f.file_type,
        }

    return MessageResponse(
        id=msg.id,
        conversation_id=msg.conversation_id,
        role=msg.role,
        content=msg.content,
        chart_data=msg.chart_data,
        rating=r,
        file_info=fi,
        created_at=msg.created_at,
    ).model_dump()


@router.get("/{conversation_id}/messages")
async def list_messages(
    conversation_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取会话的消息历史。"""
    conv_repo = ConversationRepository(db)
    conversation = await conv_repo.get_by_id(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="会话不存在")
    if conversation.user_id != user.id:
        raise HTTPException(status_code=403, detail="无权访问此会话")

    msg_repo = MessageRepository(db)
    messages = await msg_repo.list_by_conversation(conversation_id)

    data = [_format_message(msg) for msg in messages]
    return success_response(data=data)


@router.post("/{conversation_id}/messages")
async def send_message(
    conversation_id: int,
    request: MessageCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """发送消息并获取 AI 回复。"""
    if _chat_service is None:
        raise HTTPException(status_code=500, detail="聊天服务未初始化")

    conv_repo = ConversationRepository(db)
    conversation = await conv_repo.get_by_id(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="会话不存在")
    if conversation.user_id != user.id:
        raise HTTPException(status_code=403, detail="无权访问此会话")

    msg_repo = MessageRepository(db)
    file_repo = FileRepository(db)

    user_msg, assistant_msg = await _chat_service.process_message(
        conversation_id=conversation_id,
        content=request.content,
        message_repo=msg_repo,
        conversation_repo=conv_repo,
        file_repo=file_repo,
        file_service=_file_service,
        file_id=request.file_id,
    )

    # 重新查询以加载关系
    user_msg = await msg_repo.get_by_id(user_msg.id)
    assistant_msg = await msg_repo.get_by_id(assistant_msg.id)

    return success_response(
        data=ChatResponse(
            user_message=MessageResponse(**_format_message(user_msg)),
            assistant_message=MessageResponse(**_format_message(assistant_msg)),
        ).model_dump()
    )
