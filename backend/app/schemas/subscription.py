"""
订阅相关 Schema
"""

from typing import Optional

from app.schemas.base import BaseSchema, TimestampMixin


class SubscriptionBase(BaseSchema):
    """订阅基础 Schema"""

    stock_code: str
    push_enabled: bool = True
    push_time: str = "09:30"


class SubscriptionCreate(SubscriptionBase):
    """创建订阅 Schema"""


class SubscriptionUpdate(BaseSchema):
    """更新订阅 Schema"""

    push_enabled: Optional[bool] = None
    push_time: Optional[str] = None


class SubscriptionResponse(SubscriptionBase, TimestampMixin):
    """订阅响应 Schema"""

    id: int
    stock_name: Optional[str] = None


class SubscriptionListResponse(BaseSchema):
    """订阅列表响应"""

    max_limit: int
    current_count: int
    items: list[SubscriptionResponse]
