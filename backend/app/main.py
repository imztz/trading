"""
FastAPI 应用主入口
"""

import logging
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from app.api.v1 import router as api_v1_router
from app.config import settings
from app.db.connection import close_db, init_db
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from scheduler import init_scheduler, shutdown_scheduler, start_scheduler

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    应用生命周期管理
    """
    # 启动时执行
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")

    # 初始化数据库（开发环境）
    if settings.DEBUG:
        logger.info("Initializing database...")
        try:
            await init_db()
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")

    # 初始化并启动调度器
    init_scheduler()
    start_scheduler()

    yield

    # 关闭时执行
    logger.info("Shutting down...")
    shutdown_scheduler()
    await close_db()
    logger.info("Cleanup completed")


# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    description="股票数据分析与邮件推送平台 API",
    version=settings.APP_VERSION,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan,
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.DEBUG else ["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 健康检查接口
@app.get("/health", tags=["健康检查"])
async def health_check() -> dict[str, Any]:
    """
    健康检查接口
    """
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


# 根路径
@app.get("/", tags=["根路径"])
async def root() -> dict[str, Any]:
    """
    API 根路径
    """
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
    }


# 注册 API 路由
app.include_router(
    api_v1_router,
    prefix=settings.API_V1_PREFIX,
    tags=["v1"],
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
