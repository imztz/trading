#!/usr/bin/env python3
"""
初始化测试数据
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))

from sqlalchemy import select

from backend.app.core.security import get_password_hash
from backend.app.db.connection import AsyncSessionLocal, init_db
from backend.app.models.stock import Stock
from backend.app.models.subscription import Subscription
from backend.app.models.user import User, UserEmailSetting


async def setup_test_data():
    """创建测试数据"""
    print("初始化数据库...")
    await init_db()
    print("✅ 数据库初始化完成")

    async with AsyncSessionLocal() as db:
        # 检查是否已有测试用户
        result = await db.execute(select(User).where(User.email == "test@example.com"))
        user = result.scalar_one_or_none()

        if not user:
            # 创建测试用户
            user = User(
                email="test@example.com",
                hashed_password=get_password_hash("test123"),
                nickname="测试用户",
                is_active=True,
            )
            db.add(user)
            await db.flush()

            # 创建邮箱设置
            email_setting = UserEmailSetting(
                user_id=user.id, email="iszhaotz@163.com", email_enabled=True, push_time="09:30"
            )
            db.add(email_setting)
            print(f"✅ 用户创建完成，ID: {user.id}")
        else:
            print(f"✅ 用户已存在，ID: {user.id}")

        # 添加测试股票
        result = await db.execute(select(Stock).where(Stock.code == "600519"))
        stock = result.scalar_one_or_none()
        if not stock:
            stock = Stock(code="600519", name="贵州茅台", industry="白酒")
            db.add(stock)
            await db.flush()
            print("✅ 股票 600519 创建完成")
        else:
            print("✅ 股票 600519 已存在")

        # 检查订阅
        result = await db.execute(
            select(Subscription).where(
                Subscription.user_id == user.id, Subscription.stock_code == "600519"
            )
        )
        subscription = result.scalar_one_or_none()

        if not subscription:
            subscription = Subscription(user_id=user.id, stock_code="600519", push_enabled=True)
            db.add(subscription)
            print("✅ 订阅创建完成")
        else:
            print("✅ 订阅已存在")

        await db.commit()
        print("\n✅ 测试数据准备完成！")
        print(f"   用户: {user.email} (ID: {user.id})")
        print(f"   股票: 600519 贵州茅台")


if __name__ == "__main__":
    asyncio.run(setup_test_data())
