"""
突破策略
"""

from decimal import Decimal
from typing import Any, Dict, Optional

import pandas as pd
from app.core.analysis.backtest.strategies.base import BaseStrategy, Context, Signal


class BreakoutStrategy(BaseStrategy):
    """突破策略"""

    def __init__(self, params: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(params)
        self.lookback = self.params.get("lookback", 20)
        self.breakout_pct = self.params.get("breakout_pct", 0.02)
        self.stop_loss_pct = self.params.get("stop_loss_pct", 0.05)
        self.entry_price: Optional[Decimal] = None

    def initialize(self, context: Context) -> None:
        """初始化策略"""
        self.entry_price = None

    def handle_data(self, context: Context, data: pd.Series) -> Signal:
        """处理数据"""
        if "high_20" not in data or "low_20" not in data:
            return Signal("HOLD", Decimal("0"), 0, "指标未就绪")

        close = Decimal(str(data["close"]))
        Decimal(str(data["high"]))

        if context.position > 0 and self.entry_price:
            # 止损检查
            loss_pct = (close - self.entry_price) / self.entry_price
            if loss_pct < -Decimal(str(self.stop_loss_pct)):
                return Signal("SELL", close, context.position, "止损")

            # 跌破前低卖出
            if self.should_sell(context, data):
                return Signal("SELL", close, context.position, "跌破支撑位")
        else:
            if self.should_buy(context, data):
                volume = self.calculate_position_size(context, close)
                self.entry_price = close
                return Signal("BUY", close, volume, "突破前高")

        return Signal("HOLD", close, 0, "")

    def should_buy(self, context: Context, data: pd.Series) -> bool:
        """突破买入"""
        if "high_20" not in data:
            return False

        high = data["high"]
        high_20 = data["high_20"]

        if pd.isna(high_20):
            return False

        return float(high) >= float(high_20) * (1 + self.breakout_pct)

    def should_sell(self, context: Context, data: pd.Series) -> bool:
        """跌破卖出"""
        if "low_20" not in data:
            return False

        close = data["close"]
        low_20 = data["low_20"]

        if pd.isna(low_20):
            return False

        return float(close) < float(low_20)
