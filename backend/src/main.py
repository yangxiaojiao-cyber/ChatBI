"""ChatBI 应用入口。"""

import os
import sys

_this_dir = os.path.dirname(os.path.abspath(__file__))
_backend_dir = os.path.join(_this_dir, "..")
_project_root = os.path.join(_this_dir, "..", "..")

# 将项目根目录加入 Python 路径（用于导入 pycore）
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
# 将 backend 目录加入 Python 路径（用于导入 src 包）
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from pycore.core import Logger, LoggerConfig, LogLevel, ConfigManager, get_logger
from pycore.api import APIServer, APIConfig

from src.config.settings import AppSettings
from src.db.session import init_engine, init_db, close_db

# 1. 加载配置
config = ConfigManager()
config.load(AppSettings, os.path.join(os.path.dirname(__file__), "..", "config", "app.toml"))
settings: AppSettings = config.settings

# 2. 配置日志
Logger.configure(LoggerConfig(
    level=LogLevel.DEBUG if settings.debug else LogLevel.INFO,
    app_name="chatbi",
    json_format=False,
))
logger = get_logger()

# 3. 初始化数据库引擎
init_engine(settings.database_url, settings.debug)

# 4. 初始化服务
from src.services.chat import ChatService, ModelConfig
from src.services.file import FileService

file_service = FileService(
    upload_dir=os.path.join(os.path.dirname(__file__), "..", settings.upload_dir),
    max_file_size=settings.max_file_size,
)

# 模型配置
chat_model_config = ModelConfig(
    api_key=settings.deepseek_api_key,
    base_url=settings.deepseek_base_url,
    model=settings.deepseek_model,
)

analysis_model_config = ModelConfig(
    api_key=settings.qwen_api_key,
    base_url=settings.qwen_base_url,
    model=settings.qwen_model,
) if settings.qwen_api_key else None

chat_service = ChatService(
    chat_config=chat_model_config,
    analysis_config=analysis_model_config,
)

# 5. 注入服务到路由模块
from src.api.deps import set_jwt_secret
from src.api.routes.message import set_chat_service, set_file_service as set_msg_file_service
from src.api.routes.upload import set_file_service as set_upload_file_service

set_jwt_secret(settings.jwt_secret)
set_chat_service(chat_service)
set_msg_file_service(file_service)
set_upload_file_service(file_service)

# 6. 创建服务器
server = APIServer(APIConfig(
    title="ChatBI API",
    description="智能数据分析对话系统",
    version="1.0.0",
    host=settings.host,
    port=settings.port,
    debug=settings.debug,
    cors_origins=settings.cors_origins,
))

# 7. 注册生命周期
async def startup():
    await init_db()
    logger.info("ChatBI started", host=settings.host, port=settings.port)

async def shutdown():
    await chat_service.close()
    await close_db()
    logger.info("ChatBI stopped")

server.on_startup(startup)
server.on_shutdown(shutdown)

# 8. 注册路由
from src.api.routes.auth import router as auth_router
from src.api.routes.conversation import router as conversation_router
from src.api.routes.message import router as message_router
from src.api.routes.upload import router as upload_router
from src.api.routes.rating import router as rating_router
from src.api.routes.dashboard import router as dashboard_router

server.include_router(auth_router)
server.include_router(conversation_router)
server.include_router(message_router)
server.include_router(upload_router)
server.include_router(rating_router)
server.include_router(dashboard_router)

# 9. 导出 app（供 uvicorn 使用）
app = server.app
