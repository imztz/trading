"""
策略与回测数据模型
"""

from datetime import date, datetime
from decimal import Decimal as PyDecimal
from typing import Any, Optional

from app.models.base import Base
from sqlalchemy import JSON, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Numeric as Decimal


class Strategy(Base):
    """策略配置表"""

    __tablename__ = "strategies"
    __table_args__ = {"comment": "策略配置表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True, comment="用户ID"
    )

    # 策略基本信息
    name: Mapped[str] = mapped_column(String(100), nullable=False, comment="策略名称")
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="策略描述")
    strategy_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        comment="策略类型: ma_cross/breakout/capital_flow/event_driven/multi_factor",
    )

    # 策略参数
    parameters: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSON, nullable=True, comment="策略参数JSON"
    )

    # 风控参数
    stop_loss: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 4), nullable=True, comment="止损比例，如0.05表示5%"
    )
    take_profit: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 4), nullable=True, comment="止盈比例"
    )
    max_position: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 4), nullable=True, comment="最大仓位比例"
    )

    # 回测参数
    initial_capital: Mapped[PyDecimal] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=False, default=100000.00, comment="初始资金"
    )
    commission: Mapped[PyDecimal] = mapped_column(
        Decimal[PyDecimal](6, 5), nullable=False, default=0.0003, comment="手续费率"
    )
    slippage: Mapped[PyDecimal] = mapped_column(
        Decimal[PyDecimal](5, 4), nullable=False, default=0.001, comment="滑点"
    )

    is_active: Mapped[bool] = mapped_column(default=True, comment="是否启用")


class BacktestResult(Base):
    """回测结果表"""

    __tablename__ = "backtest_results"
    __table_args__ = {"comment": "回测结果表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    strategy_id: Mapped[int] = mapped_column(
        ForeignKey("strategies.id", ondelete="CASCADE"), nullable=False, index=True, comment="策略ID"
    )

    # 回测参数
    start_date: Mapped[date] = mapped_column(Date, nullable=False, comment="回测开始日期")
    end_date: Mapped[date] = mapped_column(Date, nullable=False, comment="回测结束日期")
    stock_codes: Mapped[str] = mapped_column(String(500), nullable=False, comment="回测股票代码列表")

    # 收益指标
    total_return: Mapped[PyDecimal] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=False, comment="总收益率"
    )
    annualized_return: Mapped[PyDecimal] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=False, comment="年化收益率"
    )
    benchmark_return: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="基准收益率"
    )
    excess_return: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="超额收益"
    )

    # 风险指标
    max_drawdown: Mapped[PyDecimal] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=False, comment="最大回撤"
    )
    volatility: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="波动率"
    )

    # 风险调整收益
    sharpe_ratio: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="夏普比率"
    )
    sortino_ratio: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="索提诺比率"
    )
    calmar_ratio: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="卡玛比率"
    )

    # 交易统计
    total_trades: Mapped[int] = mapped_column(Integer, nullable=False, comment="总交易次数")
    winning_trades: Mapped[int] = mapped_column(Integer, nullable=False, comment="盈利次数")
    losing_trades: Mapped[int] = mapped_column(Integer, nullable=False, comment="亏损次数")
    win_rate: Mapped[PyDecimal] = mapped_column(
        Decimal[PyDecimal](5, 4), nullable=False, comment="胜率"
    )
    avg_profit: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="平均盈利"
    )
    avg_loss: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="平均亏损"
    )
    profit_loss_ratio: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="盈亏比"
    )

    # 详细数据存储
    equity_curve: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSON, nullable=True, comment="权益曲线数据"
    )
    monthly_returns: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSON, nullable=True, comment="月度收益数据"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, comment="创建时间"
    )


class BacktestTrade(Base):
    """回测交易记录表"""

    __tablename__ = "backtest_trades"
    __table_args__ = {"comment": "回测交易记录表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    backtest_id: Mapped[int] = mapped_column(
        ForeignKey("backtest_results.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="回测结果ID",
    )

    # 交易信息
    stock_code: Mapped[str] = mapped_column(String(10), nullable=False, comment="股票代码")
    trade_type: Mapped[str] = mapped_column(String(10), nullable=False, comment="交易类型: BUY/SELL")
    trade_date: Mapped[date] = mapped_column(Date, nullable=False, comment="交易日期")
    price: Mapped[PyDecimal] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=False, comment="成交价格"
    )
    volume: Mapped[int] = mapped_column(Integer, nullable=False, comment="成交数量")
    amount: Mapped[PyDecimal] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=False, comment="成交金额"
    )

    # 费用
    commission: Mapped[PyDecimal] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=False, comment="手续费"
    )
    tax: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="印花税"
    )

    # 盈亏（卖出时）
    profit: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="盈亏金额"
    )
    profit_pct: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="盈亏比例"
    )

    # 持仓信息
    position_after: Mapped[int] = mapped_column(Integer, nullable=False, comment="交易后持仓")
    signal_reason: Mapped[Optional[str]] = mapped_column(
        String(200), nullable=True, comment="交易信号原因"
    )
