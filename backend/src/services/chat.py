"""聊天业务逻辑服务。"""

import json
import re
from dataclasses import dataclass
from typing import Any, Optional

from pycore.core import get_logger
from pycore.integrations.llm.base import LLMConfig, LLMResponse
from pycore.integrations.llm.base import Message as LLMMessage
from pycore.integrations.llm.openai_provider import OpenAIProvider

from src.db.models import Message, FileRecord
from src.repositories.conversation import ConversationRepository
from src.repositories.file import FileRepository
from src.repositories.message import MessageRepository
from src.services.file import FileService

logger = get_logger()

# ------------------------------------------------------------------
# 系统提示词
# ------------------------------------------------------------------

# DeepSeek 通用对话提示词
CHAT_SYSTEM_PROMPT = """你是 ChatBI，一个专业的数据分析助手。

## 对话规则
- 使用中文回复
- 使用 Markdown 格式（支持表格、加粗、列表等）
- 回答要有洞察力，结合上下文理解用户意图
- 如果用户说"上面那个""刚才的"等指代词，请从历史消息中推断所指内容
- 不要重复已经回答过的内容，除非用户明确要求
- 如果用户询问数据分析相关问题但未提供数据，引导他上传文件
"""

# Qwen 文件分析提示词
FILE_ANALYSIS_SYSTEM_PROMPT = """你是 ChatBI，一个专业的数据分析助手。你的职责是根据用户上传的数据文件进行深度分析，并生成可视化图表。

## 核心规则（必须严格遵守）
1. 文字分析使用 Markdown 格式（支持表格、加粗、列表等）
2. 需要生成图表时，使用以下格式输出 ECharts 配置（必须是合法的 JSON）：

```echarts
{
  "title": {"text": "月度销售额"},
  "tooltip": {"trigger": "axis"},
  "xAxis": {"type": "category", "data": ["1月", "2月", "3月"]},
  "yAxis": {"type": "value"},
  "series": [{"type": "bar", "data": [120, 200, 150], "name": "销售额"}]
}
```

3. 可以在一次回复中输出多个图表，每个图表用单独的 ```echarts 代码块包裹
4. 图表配置必须是完整的 ECharts option 对象，可以直接被 ECharts 渲染

## 图表数据填充规则（极其重要）
- **你必须根据提供的数据摘要和统计信息，计算并填入真实的数据值**
- **绝对禁止输出空数组 `data: []`**，这会导致图表无法渲染
- **绝对禁止添加类似"需要根据实际数据填充"的注释**
- 如果原始数据量大无法全部展示，请从摘要中的统计信息和示例数据中提取关键数据点
- 可以对数据进行合理的聚合（如取 Top10、按类别汇总等），但必须填入具体数值
- 如果数据不足以生成某类图表，就不要生成该图表，改用 Markdown 表格展示

## 图表类型选择原则
- 数值对比 → bar（柱状图）
- 时间趋势 → line（折线图）
- 占比分布 → pie（饼图）
- 明细展示 → 使用 Markdown 表格

## 格式注意事项
- ```echarts 代码块必须顶格写，不要缩进
- JSON 内不能有注释
- 确保 JSON 格式完全合法（所有 key 用双引号）

## 对话上下文规则
- **你必须结合对话历史来理解用户意图**，用户可能会基于之前的分析提出追问
- 如果之前已经分析过某个文件的数据，后续追问时要基于同一份数据继续分析

## 其他注意事项
- 分析要有洞察力，不要只是简单描述数据
- 图表要美观，合理使用颜色和布局
- 回复使用中文
"""

# 上下文记忆：保留最近的消息轮次数（每轮 = 1条用户 + 1条AI）
MEMORY_ROUNDS = 5  # 保留最近5轮 = 10条消息


# ------------------------------------------------------------------
# 模型配置数据类
# ------------------------------------------------------------------

@dataclass
class ModelConfig:
    """单个模型的配置。"""
    api_key: str
    base_url: str
    model: str
    temperature: float = 0.7
    max_tokens: int = 4096


# ------------------------------------------------------------------
# ChatService
# ------------------------------------------------------------------

class ChatService:
    """
    聊天服务，支持双模型路由：
    - chat_model (DeepSeek): 通用对话、意图识别
    - analysis_model (Qwen): 文件数据分析、图表生成
    """

    def __init__(
        self,
        chat_config: ModelConfig,
        analysis_config: Optional[ModelConfig] = None,
    ):
        # DeepSeek — 通用对话
        self.chat_llm_config = LLMConfig(
            api_key=chat_config.api_key,
            base_url=chat_config.base_url,
            model=chat_config.model,
            temperature=chat_config.temperature,
            max_tokens=chat_config.max_tokens,
        )
        self.chat_provider = OpenAIProvider(self.chat_llm_config)
        logger.info("Chat model initialized (DeepSeek)", model=chat_config.model)

        # Qwen — 文件数据分析（可选，不配置则全部走 DeepSeek）
        self.analysis_provider: Optional[OpenAIProvider] = None
        self.analysis_model_name: Optional[str] = None

        if analysis_config and analysis_config.api_key:
            self.analysis_llm_config = LLMConfig(
                api_key=analysis_config.api_key,
                base_url=analysis_config.base_url,
                model=analysis_config.model,
                temperature=analysis_config.temperature,
                max_tokens=analysis_config.max_tokens,
            )
            self.analysis_provider = OpenAIProvider(self.analysis_llm_config)
            self.analysis_model_name = analysis_config.model
            logger.info("Analysis model initialized (Qwen)", model=analysis_config.model)
        else:
            logger.info("Analysis model not configured, using chat model for all tasks")

    def _select_provider(self, has_file_context: bool) -> tuple[OpenAIProvider, str]:
        """
        根据是否有文件上下文选择模型。

        返回 (provider, system_prompt)。
        """
        if has_file_context and self.analysis_provider:
            logger.info("Routing to analysis model (Qwen)", reason="file_context")
            return self.analysis_provider, FILE_ANALYSIS_SYSTEM_PROMPT
        else:
            prompt = FILE_ANALYSIS_SYSTEM_PROMPT if has_file_context else CHAT_SYSTEM_PROMPT
            logger.info("Routing to chat model (DeepSeek)", has_file=has_file_context)
            return self.chat_provider, prompt

    async def process_message(
        self,
        conversation_id: int,
        content: str,
        message_repo: MessageRepository,
        conversation_repo: ConversationRepository,
        file_repo: FileRepository,
        file_service: FileService,
        file_id: Optional[int] = None,
    ) -> tuple[Message, Message]:
        """
        处理用户消息并生成 AI 回复。

        路由策略：
        - 有文件上下文 → Qwen（文件分析专精）
        - 无文件上下文 → DeepSeek（通用对话）

        返回 (user_message, assistant_message)。
        """
        # 1. 保存用户消息
        user_message = await message_repo.create(
            conversation_id=conversation_id,
            role="user",
            content=content,
        )

        # 2. 构建文件上下文
        file_context = ""

        # 2a. 如果当前消息带了 file_id，直接加载该文件
        if file_id:
            file_record = await file_repo.get_by_id(file_id)
            if file_record and file_record.data_summary:
                await file_repo.update_message_id(file_id, user_message.id)
                file_context = file_service.build_data_context(file_record.data_summary)
                logger.info("File context loaded from file_id", file_id=file_id)

        # 2b. 如果没有 file_id，尝试查找该会话中最近上传的文件
        if not file_context:
            conv_files = await file_repo.get_by_conversation(conversation_id)
            if conv_files:
                for f in conv_files:
                    if f.data_summary:
                        file_context = file_service.build_data_context(f.data_summary)
                        logger.info(
                            "File context loaded from conversation history",
                            file_id=f.id,
                            file_name=f.original_name,
                        )
                        break

        # 3. 选择模型 & 构建 LLM 消息
        has_file = bool(file_context)
        provider, system_prompt = self._select_provider(has_file)

        history = await message_repo.list_by_conversation(conversation_id)
        llm_messages = self._build_llm_messages(history, file_context, system_prompt)

        # 4. 调用 LLM
        try:
            response = await provider.chat(llm_messages)
            assistant_content = response.content or "抱歉，我无法生成回复。"
        except Exception as e:
            error_str = str(e)
            logger.error("LLM call failed", error=error_str)
            assistant_content = self._format_error(error_str)

        # 5. 解析图表数据
        chart_data = self._extract_charts(assistant_content)

        # 6. 保存 AI 回复
        assistant_message = await message_repo.create(
            conversation_id=conversation_id,
            role="assistant",
            content=assistant_content,
            chart_data=chart_data if chart_data else None,
        )

        # 7. 更新会话标题（如果是第一条消息）
        messages = await message_repo.list_by_conversation(conversation_id)
        user_messages = [m for m in messages if m.role == "user"]
        if len(user_messages) == 1:
            title = content[:20].strip()
            if not title:
                title = "新对话"
            await conversation_repo.update_title(conversation_id, title)

        # 8. 更新会话时间戳
        await conversation_repo.touch(conversation_id)

        return user_message, assistant_message

    # ------------------------------------------------------------------
    # 构建 LLM 消息
    # ------------------------------------------------------------------

    def _build_llm_messages(
        self,
        history: list[Message],
        file_context: str,
        system_prompt: str,
    ) -> list[LLMMessage]:
        """
        构建发送给 LLM 的消息列表。

        结构：
        [system] 系统提示词（根据路由选择不同 prompt）
        [system] 文件数据摘要（如有）
        [user/assistant] 最近 N 轮对话历史（清洗后）
        """
        messages = [LLMMessage.system(system_prompt)]

        # 注入文件数据上下文
        if file_context:
            messages.append(LLMMessage.system(
                f"用户上传了数据文件，以下是数据摘要：\n\n{file_context}"
            ))

        if not history:
            return messages

        # 取最近 MEMORY_ROUNDS * 2 条消息
        max_messages = MEMORY_ROUNDS * 2
        recent = history[-max_messages:]

        # 清洗并添加历史消息
        for msg in recent:
            if msg.role == "user":
                messages.append(LLMMessage.user(msg.content))
            elif msg.role == "assistant":
                cleaned = self._clean_assistant_content(msg.content)
                if cleaned:
                    messages.append(LLMMessage.assistant(cleaned))

        logger.debug(
            "LLM messages built",
            total=len(messages),
            history_count=len(recent),
            has_file_context=bool(file_context),
        )
        return messages

    # ------------------------------------------------------------------
    # 辅助方法
    # ------------------------------------------------------------------

    @staticmethod
    def _clean_assistant_content(content: str) -> str:
        """清洗 AI 回复，用摘要替换 ECharts JSON 块以节省 token。"""
        if not content:
            return ""

        pattern = r"[ \t]*```echarts\s*\n([\s\S]*?)\n[ \t]*```"

        def _replace_chart(match: re.Match) -> str:
            try:
                raw = match.group(1).strip()
                cleaned_json = "\n".join(line.strip() for line in raw.split("\n"))
                chart_config = json.loads(cleaned_json)

                title = "图表"
                if isinstance(chart_config.get("title"), dict):
                    title = chart_config["title"].get("text", "图表")
                elif isinstance(chart_config.get("title"), str):
                    title = chart_config["title"]

                chart_type = "unknown"
                series = chart_config.get("series", [])
                if series and isinstance(series, list) and len(series) > 0:
                    chart_type = series[0].get("type", "unknown")

                return f"[已生成{chart_type}图表: {title}]"
            except Exception:
                return "[已生成图表]"

        result = re.sub(pattern, _replace_chart, content)
        result = re.sub(r"\n{3,}", "\n\n", result).strip()
        return result

    def _extract_charts(self, content: str) -> list[dict[str, Any]]:
        """从 LLM 回复中提取 ECharts 图表配置。"""
        charts = []
        pattern = r"[ \t]*```echarts\s*\n([\s\S]*?)\n[ \t]*```"
        matches = re.findall(pattern, content)

        for match in matches:
            try:
                cleaned = "\n".join(line.strip() for line in match.strip().split("\n"))
                chart_config = json.loads(cleaned)

                title = "图表"
                if isinstance(chart_config.get("title"), dict):
                    title = chart_config["title"].get("text", "图表")
                elif isinstance(chart_config.get("title"), str):
                    title = chart_config["title"]

                charts.append({
                    "title": title,
                    "option": chart_config,
                })
            except json.JSONDecodeError as e:
                logger.warning("Failed to parse chart JSON", error=str(e), raw=match[:100])
                continue

        return charts

    @staticmethod
    def _format_error(error_str: str) -> str:
        """根据错误类型生成友好提示。"""
        if "401" in error_str or "authentication" in error_str.lower() or "invalid" in error_str.lower():
            return (
                "⚠️ **API Key 认证失败**\n\n"
                "请检查 `backend/config/app.toml` 中的模型 API Key 配置：\n"
                "- DeepSeek: `deepseek_api_key`\n"
                "- Qwen: `qwen_api_key`\n\n"
                "保存后重启后端生效。"
            )
        elif "rate" in error_str.lower() or "429" in error_str:
            return "⚠️ **请求频率超限**，请稍后再试。"
        elif "timeout" in error_str.lower():
            return "⚠️ **请求超时**，AI 服务响应较慢，请稍后重试。"
        elif "insufficient" in error_str.lower() or "quota" in error_str.lower():
            return "⚠️ **API 额度不足**，请检查账户余额。"
        else:
            return f"⚠️ **AI 服务异常**，请稍后重试。\n\n错误详情: {error_str}"

    async def close(self):
        """关闭所有 LLM 连接。"""
        await self.chat_provider.close()
        if self.analysis_provider:
            await self.analysis_provider.close()
