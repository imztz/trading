"""
资金流向策略
"""

from decimal import Decimal
from typing import Any, Dict, Optional

import pandas as pd
from app.core.analysis.backtest.strategies.base import BaseStrategy, Context, Signal


class CapitalFlowStrategy(BaseStrategy):
    """资金流向策略"""

    def __init__(self, params: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(params)
        self.inflow_days = self.params.get("inflow_days", 3)
        self.threshold = self.params.get("threshold", 1000000)
        self.stop_loss_pct = self.params.get("stop_loss_pct", 0.05)
        self.consecutive_inflow = 0

    def initialize(self, context: Context) -> None:
        """初始化策略"""
        self.consecutive_inflow = 0

    def handle_data(self, context: Context, data: pd.Series) -> Signal:
        """处理数据"""
        close = Decimal(str(data["close"]))

        if context.position > 0:
            # 止损检查
            if data.get("entry_price"):
                entry = Decimal(str(data["entry_price"]))
                loss_pct = (close - entry) / entry
                if loss_pct < -Decimal(str(self.stop_loss_pct)):
                    self.consecutive_inflow = 0
                    return Signal("SELL", close, context.position, "止损")

            # 资金流出卖出
            if self.should_sell(context, data):
                self.consecutive_inflow = 0
                return Signal("SELL", close, context.position, "资金流出")
        else:
            if self.should_buy(context, data):
                volume = self.calculate_position_size(context, close)
                return Signal("BUY", close, volume, "资金持续流入")

        return Signal("HOLD", close, 0, "")

    def should_buy(self, context: Context, data: pd.Series) -> bool:
        """资金持续流入买入"""
        if "main_net" not in data:
            return False

        main_net = data["main_net"]

        if pd.isna(main_net):
            return False

        if float(main_net) > self.threshold:
            self.consecutive_inflow += 1
        else:
            self.consecutive_inflow = 0

        return self.consecutive_inflow >= self.inflow_days

    def should_sell(self, context: Context, data: pd.Series) -> bool:
        """资金流出卖出"""
        if "main_net" not in data:
            return False

        main_net = data["main_net"]

        if pd.isna(main_net):
            return False

        return float(main_net) < -self.threshold
