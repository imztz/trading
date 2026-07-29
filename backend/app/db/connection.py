"""
数据库连接管理
提供 PostgreSQL 和 Redis 的连接
"""

from typing import AsyncGenerator

from app.config import settings
from redis import asyncio as aioredis
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# 创建异步引擎
async_engine = create_async_engine(
    settings.async_database_url,
    echo=settings.DEBUG,  # 调试模式下打印SQL
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # 连接前ping，避免使用失效连接
)

# 创建异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Redis 连接池
redis_pool = None


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库会话
    用于 FastAPI 依赖注入
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_redis() -> aioredis.Redis:
    """
    获取 Redis 连接
    """
    global redis_pool
    if redis_pool is None:
        redis_pool = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return redis_pool


async def close_redis() -> None:
    """
    关闭 Redis 连接
    """
    global redis_pool
    if redis_pool:
        await redis_pool.close()
        redis_pool = None


async def init_db() -> None:
    """
    初始化数据库
    创建所有表（仅用于开发，生产环境使用 Alembic）
    """
    from app.models.base import Base

    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """
    关闭数据库连接
    """
    await async_engine.dispose()
    await close_redis()
