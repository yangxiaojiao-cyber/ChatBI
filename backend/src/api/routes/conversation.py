"""会话路由。"""

from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from pycore.api import APIRouter, success_response, error_response
from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.models.conversation import ConversationCreate, ConversationResponse
from src.repositories.conversation import ConversationRepository

router = APIRouter(prefix="/api/conversations", tags=["会话"])


@router.get("")
async def list_conversations(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取当前用户的会话列表。"""
    repo = ConversationRepository(db)
    conversations = await repo.list_by_user(user.id)

    data = [
        ConversationResponse.model_validate(conv).model_dump()
        for conv in conversations
    ]
    return success_response(data=data)


@router.post("")
async def create_conversation(
    request: ConversationCreate = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """新建会话。"""
    title = "新对话"
    if request and request.title:
        title = request.title

    repo = ConversationRepository(db)
    conversation = await repo.create(user.id, title)

    return success_response(
        data=ConversationResponse.model_validate(conversation).model_dump(),
        message="会话创建成功",
    )


@router.get("/{conversation_id}")
async def get_conversation(
    conversation_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取会话详情。"""
    repo = ConversationRepository(db)
    conversation = await repo.get_by_id(conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="会话不存在")
    if conversation.user_id != user.id:
        raise HTTPException(status_code=403, detail="无权访问此会话")

    return success_response(
        data=ConversationResponse.model_validate(conversation).model_dump()
    )


@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除会话。"""
    repo = ConversationRepository(db)
    conversation = await repo.get_by_id(conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="会话不存在")
    if conversation.user_id != user.id:
        raise HTTPException(status_code=403, detail="无权删除此会话")

    await repo.delete_by_id(conversation_id)
    return success_response(message="会话已删除")
