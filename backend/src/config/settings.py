"""应用配置定义。"""

from pycore.core import BaseSettings


class AppSettings(BaseSettings):
    """ChatBI 应用配置。"""

    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000
    database_url: str = "sqlite+aiosqlite:///./chatbi.db"
    cors_origins: list[str] = ["http://localhost:5173"]
    jwt_secret: str = "chatbi-secret-key-change-me-in-production"
    upload_dir: str = "uploads"
    max_file_size: int = 20 * 1024 * 1024  # 20MB

    # DeepSeek — 意图识别 / 通用对话问答
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    deepseek_model: str = "deepseek-chat"

    # Qwen (通义千问) — 上传文件数据分析
    qwen_api_key: str = ""
    qwen_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    qwen_model: str = "qwen-plus"

    # Embedding 向量模型（预留）
    embedding_api_key: str = ""
    embedding_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    embedding_model: str = "text-embedding-v4"
