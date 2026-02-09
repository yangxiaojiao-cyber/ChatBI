"""数据库会话管理。"""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from pycore.core import get_logger

logger = get_logger()

# 全局引擎和会话工厂（在 init_db 中初始化）
engine = None
async_session_factory = None


def init_engine(database_url: str, debug: bool = False):
    """初始化数据库引擎。"""
    global engine, async_session_factory
    engine = create_async_engine(database_url, echo=debug)
    async_session_factory = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    logger.info("Database engine initialized", url=database_url)


async def get_db():
    """获取数据库会话的依赖注入函数。"""
    if async_session_factory is None:
        raise RuntimeError("Database not initialized. Call init_engine() first.")
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_db():
    """创建所有数据库表。"""
    from src.db.models import Base

    if engine is None:
        raise RuntimeError("Database engine not initialized.")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created")


async def close_db():
    """关闭数据库连接。"""
    global engine
    if engine:
        await engine.dispose()
        logger.info("Database connection closed")
