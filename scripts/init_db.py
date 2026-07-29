"""
数据库初始化脚本
用于创建数据库、运行迁移、导入基础数据
"""

import asyncio
import logging

from sqlalchemy import text

from backend.app.core.data.akshare_client import AKShareClient
from backend.app.db.connection import async_engine, init_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def create_database():
    """创建数据库（如果不存在）"""
    # 连接到默认 postgres 数据库
    from sqlalchemy.ext.asyncio import create_async_engine

    # 从配置中提取连接信息
    from backend.app.config import settings

    # 构造连接到 postgres 数据库的 URL
    db_url = settings.async_database_url
    postgres_url = db_url.rsplit("/", 1)[0] + "/postgres"

    engine = create_async_engine(postgres_url, isolation_level="AUTOCOMMIT")

    async with engine.connect() as conn:
        # 检查数据库是否存在
        db_name = settings.DATABASE_URL.rsplit("/", 1)[-1].split("?")[0]
        result = await conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'"))
        exists = result.scalar()

        if not exists:
            logger.info(f"Creating database: {db_name}")
            await conn.execute(text(f"CREATE DATABASE {db_name}"))
            logger.info("Database created successfully")
        else:
            logger.info(f"Database {db_name} already exists")

    await engine.dispose()


async def init_tables():
    """初始化数据表"""
    logger.info("Creating tables...")
    await init_db()
    logger.info("Tables created successfully")


async def import_stock_list():
    """导入股票列表"""
    from sqlalchemy import select

    from backend.app.db.connection import AsyncSessionLocal
    from backend.app.models.stock import Stock

    logger.info("Importing stock list...")

    async with AsyncSessionLocal() as db:
        # 检查是否已有数据
        result = await db.execute(select(Stock))
        existing = result.scalars().all()

        if existing:
            logger.info(f"Stock list already imported ({len(existing)} stocks)")
            return

        # 从 AKShare 获取股票列表
        client = AKShareClient()
        df = client.get_stock_list()

        if df.empty:
            logger.warning("Failed to get stock list from AKShare")
            return

        # 导入数据库
        stocks = []
        for _, row in df.iterrows():
            stock = Stock(
                code=row["code"],
                name=row["name"],
            )
            stocks.append(stock)

        db.add_all(stocks)
        await db.commit()

        logger.info(f"Imported {len(stocks)} stocks")


async def main():
    """主函数"""
    logger.info("Starting database initialization...")

    try:
        # 创建数据库
        await create_database()

        # 创建表
        await init_tables()

        # 导入股票列表
        await import_stock_list()

        logger.info("Database initialization completed!")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
