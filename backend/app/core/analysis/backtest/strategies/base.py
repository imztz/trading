"""
策略基类
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Optional

import pandas as pd


@dataclass
class Context:
    """策略上下文"""

    stock_code: str
    current_date: str
    position: int = 0
    cash: Decimal = Decimal("100000")
    portfolio_value: Decimal = Decimal("100000")


@dataclass
class Signal:
    """交易信号"""

    action: str  # BUY/SELL/HOLD
    price: Decimal
    volume: int
    reason: str = ""


class BaseStrategy(ABC):
    """策略基类"""

    def __init__(self, params: Optional[dict[str, Any]] = None):
        self.params = params or {}
        self.name = self.__class__.__name__

    @abstractmethod
    def initialize(self, context: Context) -> None:
        """初始化策略"""

    @abstractmethod
    def handle_data(self, context: Context, data: pd.Series) -> Signal:
        """处理每一根K线"""

    def should_buy(self, context: Context, data: pd.Series) -> bool:
        """买入信号"""
        return False

    def should_sell(self, context: Context, data: pd.Series) -> bool:
        """卖出信号"""
        return False

    def calculate_position_size(
        self,
        context: Context,
        price: Decimal,
    ) -> int:
        """计算仓位大小"""
        max_position_value = context.portfolio_value * Decimal("0.2")  # 单只股票最多20%
        return int(max_position_value / price)
