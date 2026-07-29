"""
策略回测 Schema
"""

from datetime import date
from decimal import Decimal
from typing import Any

from pydantic import BaseModel


class StrategyCreateRequest(BaseModel):
    """创建策略请求"""

    name: str
    description: str | None
    strategy_type: str
    parameters: dict[str, Any] | None
    stop_loss: Decimal | None
    take_profit: Decimal | None
    max_position: Decimal | None
    initial_capital: Decimal = Decimal("100000")


class StrategyResponse(BaseModel):
    """策略响应"""

    id: int
    name: str
    description: str | None
    strategy_type: str
    parameters: dict[str, Any] | None
    stop_loss: Decimal | None
    take_profit: Decimal | None
    max_position: Decimal | None
    initial_capital: Decimal
    is_active: bool


class BacktestRunRequest(BaseModel):
    """运行回测请求"""

    strategy_id: int
    stock_codes: list[str]
    start_date: date
    end_date: date


class TradeResponse(BaseModel):
    """交易记录响应"""

    stock_code: str
    trade_type: str
    trade_date: date
    price: Decimal
    volume: int
    amount: Decimal
    commission: Decimal
    tax: Decimal | None
    profit: Decimal | None
    profit_pct: Decimal | None
    signal_reason: str
    position_after: int


class BacktestResultResponse(BaseModel):
    """回测结果响应"""

    id: int
    strategy_id: int
    start_date: date
    end_date: date
    stock_codes: str

    # 收益指标
    total_return: Decimal
    annualized_return: Decimal
    benchmark_return: Decimal | None
    excess_return: Decimal | None

    # 风险指标
    max_drawdown: Decimal
    volatility: Decimal | None

    # 风险调整收益
    sharpe_ratio: Decimal | None
    sortino_ratio: Decimal | None
    calmar_ratio: Decimal | None

    # 交易统计
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: Decimal
    avg_profit: Decimal | None
    avg_loss: Decimal | None
    profit_loss_ratio: Decimal | None

    # 详细数据
    equity_curve: dict[str, Any] | None
    monthly_returns: dict[str, Any] | None

    created_at: str
