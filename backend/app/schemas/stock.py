"""
股票相关 Schema
"""

from datetime import date
from decimal import Decimal
from typing import List, Optional

from app.schemas.base import BaseSchema, TimestampMixin


class StockBase(BaseSchema):
    """股票基础 Schema"""

    code: str
    name: str
    full_name: Optional[str] = None
    industry: Optional[str] = None
    sector: Optional[str] = None
    listing_date: Optional[date] = None


class StockCreate(StockBase):
    """创建股票 Schema"""


class StockResponse(StockBase, TimestampMixin):
    """股票响应 Schema"""

    id: int
    is_active: bool

    # 最新行情数据
    price: Optional[Decimal] = None
    change_percent: Optional[Decimal] = None
    volume: Optional[int] = None
    turnover: Optional[Decimal] = None


class StockListResponse(BaseSchema):
    """股票列表响应"""

    total: int
    items: List[StockResponse]


class KLineData(BaseSchema):
    """K线数据 Schema"""

    date: date
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int
    amount: Optional[Decimal] = None
