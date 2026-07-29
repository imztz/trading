"""
策略库
"""

from app.core.analysis.backtest.strategies.base import BaseStrategy
from app.core.analysis.backtest.strategies.breakout import BreakoutStrategy
from app.core.analysis.backtest.strategies.capital_flow import CapitalFlowStrategy
from app.core.analysis.backtest.strategies.ma_cross import MACrossStrategy

__all__ = [
    "BaseStrategy",
    "MACrossStrategy",
    "BreakoutStrategy",
    "CapitalFlowStrategy",
]
