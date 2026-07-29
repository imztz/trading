"""
均线交叉策略
"""

from decimal import Decimal
from typing import Any, Dict, Optional

import pandas as pd
from app.core.analysis.backtest.strategies.base import BaseStrategy, Context, Signal


class MACrossStrategy(BaseStrategy):
    """均线金叉死叉策略"""

    def __init__(self, params: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(params)
        self.short_window = self.params.get("short_window", 5)
        self.long_window = self.params.get("long_window", 20)
        self.hold_days = 0
        self.max_hold_days = self.params.get("max_hold_days", 20)

    def initialize(self, context: Context) -> None:
        """初始化策略"""
        self.hold_days = 0

    def handle_data(self, context: Context, data: pd.Series) -> Signal:
        """处理数据"""
        if "short_ma" not in data or "long_ma" not in data:
            return Signal("HOLD", Decimal("0"), 0, "指标未就绪")

        Decimal(str(data["short_ma"]))
        Decimal(str(data["long_ma"]))
        close = Decimal(str(data["close"]))

        if context.position > 0:
            self.hold_days += 1

            # 止盈止损或死叉卖出
            if self.should_sell(context, data):
                return Signal("SELL", close, context.position, f"死叉或持仓{self.hold_days}天")
        else:
            self.hold_days = 0
            if self.should_buy(context, data):
                volume = self.calculate_position_size(context, close)
                return Signal("BUY", close, volume, "金叉买入")

        return Signal("HOLD", close, 0, "")

    def should_buy(self, context: Context, data: pd.Series) -> bool:
        """金叉买入"""
        if "short_ma" not in data or "long_ma" not in data:
            return False

        short_ma = data["short_ma"]
        long_ma = data["long_ma"]

        if pd.isna(short_ma) or pd.isna(long_ma):
            return False

        return float(short_ma) > float(long_ma)

    def should_sell(self, context: Context, data: pd.Series) -> bool:
        """死叉卖出"""
        if "short_ma" not in data or "long_ma" not in data:
            return False

        short_ma = data["short_ma"]
        long_ma = data["long_ma"]

        if pd.isna(short_ma) or pd.isna(long_ma):
            return False

        # 死叉或持仓超时
        if float(short_ma) < float(long_ma):
            return True

        if self.hold_days >= self.max_hold_days:
            return True

        return False
