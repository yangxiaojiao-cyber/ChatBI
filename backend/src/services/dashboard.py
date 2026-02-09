"""看板数据服务。"""

from typing import Any, Optional

from pycore.core import get_logger

from src.db.models import Conversation, FileRecord, Message
from src.repositories.conversation import ConversationRepository
from src.repositories.file import FileRepository
from src.repositories.message import MessageRepository

logger = get_logger()


class DashboardService:
    """看板服务，聚合会话的图表数据。"""

    async def get_dashboard_data(
        self,
        conversation_id: int,
        conversation_repo: ConversationRepository,
        message_repo: MessageRepository,
        file_repo: FileRepository,
    ) -> dict[str, Any]:
        """获取指定会话的看板数据。"""
        # 1. 获取会话信息
        conversation = await conversation_repo.get_by_id(conversation_id)
        if not conversation:
            raise ValueError("会话不存在")

        # 2. 获取文件信息
        files = await file_repo.get_by_conversation(conversation_id)
        file_info = None
        if files:
            latest_file = files[0]  # 最新的文件
            summary = latest_file.data_summary or {}
            file_info = {
                "original_name": latest_file.original_name,
                "file_size": latest_file.file_size,
                "row_count": summary.get("row_count"),
                "columns": summary.get("columns"),
            }

        # 3. 获取所有包含图表的消息
        chart_messages = await message_repo.list_with_charts(conversation_id)
        charts = []
        for msg in chart_messages:
            if msg.chart_data:
                for chart in msg.chart_data:
                    charts.append({
                        "message_id": msg.id,
                        "title": chart.get("title", "图表"),
                        "chart_data": chart.get("option", chart),
                        "created_at": msg.created_at.isoformat() if msg.created_at else None,
                    })

        return {
            "conversation": {
                "id": conversation.id,
                "title": conversation.title,
            },
            "file_info": file_info,
            "charts": charts,
        }
