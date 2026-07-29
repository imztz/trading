"""
订阅管理服务
"""

from typing import List, Optional

from app.models.subscription import Subscription
from app.schemas.subscription import SubscriptionCreate, SubscriptionUpdate
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class SubscriptionService:
    """订阅管理服务类"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_subscriptions(self, user_id: int) -> List[Subscription]:
        """
        获取用户的订阅列表
        """
        query = (
            select(Subscription)
            .where(Subscription.user_id == user_id)
            .order_by(Subscription.created_at.desc())
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_subscription_count(self, user_id: int) -> int:
        """
        获取用户订阅数量
        """
        query = select(Subscription).where(Subscription.user_id == user_id)
        result = await self.db.execute(query)
        return len(result.scalars().all())

    async def create_subscription(
        self,
        user_id: int,
        subscription_data: SubscriptionCreate,
    ) -> Subscription:
        """
        创建订阅
        """
        # 检查是否已订阅
        existing = await self._get_subscription_by_code(user_id, subscription_data.stock_code)
        if existing:
            # 如果已存在，更新设置
            existing.push_enabled = subscription_data.push_enabled
            existing.push_time = subscription_data.push_time
            await self.db.commit()
            await self.db.refresh(existing)
            return existing

        # 创建新订阅
        subscription = Subscription(
            user_id=user_id,
            stock_code=subscription_data.stock_code,
            push_enabled=subscription_data.push_enabled,
            push_time=subscription_data.push_time,
        )
        self.db.add(subscription)
        await self.db.commit()
        await self.db.refresh(subscription)
        return subscription

    async def update_subscription(
        self,
        subscription_id: int,
        user_id: int,
        update_data: SubscriptionUpdate,
    ) -> Optional[Subscription]:
        """
        更新订阅设置
        """
        query = select(Subscription).where(
            Subscription.id == subscription_id,
            Subscription.user_id == user_id,
        )
        result = await self.db.execute(query)
        subscription = result.scalar_one_or_none()

        if not subscription:
            return None

        if update_data.push_enabled is not None:
            subscription.push_enabled = update_data.push_enabled
        if update_data.push_time is not None:
            subscription.push_time = update_data.push_time

        await self.db.commit()
        await self.db.refresh(subscription)
        return subscription

    async def delete_subscription(self, subscription_id: int, user_id: int) -> bool:
        """
        删除订阅
        """
        query = select(Subscription).where(
            Subscription.id == subscription_id,
            Subscription.user_id == user_id,
        )
        result = await self.db.execute(query)
        subscription = result.scalar_one_or_none()

        if not subscription:
            return False

        await self.db.delete(subscription)
        await self.db.commit()
        return True

    async def _get_subscription_by_code(
        self,
        user_id: int,
        stock_code: str,
    ) -> Optional[Subscription]:
        """
        根据代码获取订阅
        """
        query = select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.stock_code == stock_code,
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
