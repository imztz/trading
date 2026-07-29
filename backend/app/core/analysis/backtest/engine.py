"""
回测引擎
"""

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional

import pandas as pd
from app.core.analysis.backtest.strategies.base import BaseStrategy, Context, Signal
from app.models.stock import StockDailyData
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass
class BacktestConfig:
    """回测配置"""

    initial_capital: Decimal = Decimal("100000")
    commission: Decimal = Decimal("0.0003")
    slippage: Decimal = Decimal("0.001")
    tax: Decimal = Decimal("0.001")


@dataclass
class Trade:
    """交易记录"""

    stock_code: str
    trade_type: str
    trade_date: date
    price: Decimal
    volume: int
    amount: Decimal
    commission: Decimal
    tax: Decimal = Decimal("0")
    profit: Optional[Decimal] = None
    profit_pct: Optional[Decimal] = None
    signal_reason: str = ""
    position_after: int = 0


@dataclass
class BacktestResult:
    """回测结果"""

    # 收益指标
    total_return: Decimal = Decimal("0")
    annualized_return: Decimal = Decimal("0")
    benchmark_return: Decimal = Decimal("0")

    # 风险指标
    max_drawdown: Decimal = Decimal("0")
    volatility: Decimal = Decimal("0")

    # 风险调整收益
    sharpe_ratio: Decimal = Decimal("0")
    sortino_ratio: Decimal = Decimal("0")

    # 交易统计
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: Decimal = Decimal("0")
    profit_loss_ratio: Decimal = Decimal("0")
    avg_profit: Decimal = Decimal("0")
    avg_loss: Decimal = Decimal("0")

    # 详细数据
    equity_curve: List[Dict[str, Any]] = field(default_factory=list)
    trades: List[Trade] = field(default_factory=list)
    monthly_returns: Dict[str, float] = field(default_factory=dict)


class BacktestEngine:
    """回测引擎"""

    def __init__(
        self,
        db: AsyncSession,
        config: Optional[BacktestConfig] = None,
    ) -> None:
        self.db = db
        self.config = config or BacktestConfig()

    async def fetch_data(
        self,
        stock_code: str,
        start_date: date,
        end_date: date,
    ) -> pd.DataFrame:
        """获取股票数据"""
        result = await self.db.execute(
            select(StockDailyData)
            .where(StockDailyData.stock_code == stock_code)
            .where(StockDailyData.trade_date >= start_date)
            .where(StockDailyData.trade_date <= end_date)
            .order_by(StockDailyData.trade_date)
        )
        data = list(result.scalars().all())

        if not data:
            return pd.DataFrame()

        df_data = [
            {
                "date": d.trade_date,
                "open": float(d.open_price) if d.open_price else 0,
                "high": float(d.high_price) if d.high_price else 0,
                "low": float(d.low_price) if d.low_price else 0,
                "close": float(d.close_price) if d.close_price else 0,
                "volume": float(d.volume) if d.volume else 0,
                "amount": float(d.amount) if d.amount else 0,
            }
            for d in data
        ]
        return pd.DataFrame(df_data)

    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算技术指标"""
        if df.empty:
            return df

        # 均线
        df["short_ma"] = df["close"].rolling(window=5).mean()
        df["long_ma"] = df["close"].rolling(window=20).mean()

        # 突破指标
        df["high_20"] = df["high"].rolling(window=20).max().shift(1)
        df["low_20"] = df["low"].rolling(window=20).min().shift(1)

        return df

    async def run_backtest(
        self,
        strategy: BaseStrategy,
        stock_codes: list[str],
        start_date: date,
        end_date: date,
    ) -> BacktestResult:
        """执行回测"""
        result = BacktestResult()

        capital = self.config.initial_capital
        positions: dict[str, int] = {}
        entry_prices: dict[str, Decimal] = {}
        equity_curve: list[dict[str, Any]] = []
        trades: list[Trade] = []

        trading_days = 0

        for stock_code in stock_codes:
            df = await self.fetch_data(stock_code, start_date, end_date)
            if df.empty:
                continue

            df = self.calculate_indicators(df)
            trading_days = len(df)

            context = Context(
                stock_code=stock_code,
                current_date="",
                cash=capital,
                portfolio_value=capital,
            )

            strategy.initialize(context)

            for idx, row in df.iterrows():
                context.current_date = row["date"].isoformat()
                context.position = positions.get(stock_code, 0)

                if stock_code in entry_prices:
                    row["entry_price"] = float(entry_prices[stock_code])

                signal = strategy.handle_data(context, row)

                if signal.action == "BUY" and signal.volume > 0:
                    trade = self._execute_buy(
                        stock_code,
                        row["date"],
                        signal,
                        positions,
                        capital,
                    )
                    if trade:
                        trades.append(trade)
                        positions[stock_code] = trade.position_after
                        entry_prices[stock_code] = signal.price
                        capital -= trade.amount + trade.commission

                elif signal.action == "SELL" and context.position > 0:
                    trade = self._execute_sell(
                        stock_code,
                        row["date"],
                        signal,
                        positions,
                        entry_prices.get(stock_code, signal.price),
                    )
                    trades.append(trade)
                    positions[stock_code] = trade.position_after
                    capital += trade.amount - trade.commission - trade.tax

                # 计算当前权益
                position_value = (
                    sum(
                        positions.get(code, 0)
                        * Decimal(str(df[df["date"] == row["date"]]["close"].values[0]))
                        for code in positions
                    )
                    if positions
                    else Decimal("0")
                )

                portfolio_value = capital + position_value

                equity_curve.append(
                    {
                        "date": row["date"].isoformat(),
                        "portfolio_value": float(portfolio_value),
                        "cash": float(capital),
                    }
                )

        # 计算回测结果
        result = self._calculate_metrics(
            result,
            equity_curve,
            trades,
            trading_days,
        )

        return result

    def _execute_buy(
        self,
        stock_code: str,
        trade_date: date,
        signal: Signal,
        positions: Dict[str, int],
        available_capital: Decimal,
    ) -> Optional[Trade]:
        """执行买入"""
        price = signal.price * (Decimal("1") + self.config.slippage)
        max_shares = int(available_capital / price)
        volume = min(signal.volume, max_shares)

        if volume <= 0:
            return None

        amount = price * volume
        commission = amount * self.config.commission

        return Trade(
            stock_code=stock_code,
            trade_type="BUY",
            trade_date=trade_date,
            price=price,
            volume=volume,
            amount=amount,
            commission=commission,
            signal_reason=signal.reason,
            position_after=positions.get(stock_code, 0) + volume,
        )

    def _execute_sell(
        self,
        stock_code: str,
        trade_date: date,
        signal: Signal,
        positions: dict[str, int],
        entry_price: Decimal,
    ) -> Trade:
        """执行卖出"""
        price = signal.price * (Decimal("1") - self.config.slippage)
        volume = min(signal.volume, positions.get(stock_code, 0))

        amount = price * volume
        commission = amount * self.config.commission
        tax = amount * self.config.tax

        profit = (price - entry_price) * volume - commission - tax
        profit_pct = (price - entry_price) / entry_price if entry_price > 0 else Decimal("0")

        return Trade(
            stock_code=stock_code,
            trade_type="SELL",
            trade_date=trade_date,
            price=price,
            volume=volume,
            amount=amount,
            commission=commission,
            tax=tax,
            profit=profit,
            profit_pct=profit_pct,
            signal_reason=signal.reason,
            position_after=positions.get(stock_code, 0) - volume,
        )

    def _calculate_metrics(
        self,
        result: BacktestResult,
        equity_curve: list[dict[str, Any]],
        trades: list[Trade],
        trading_days: int,
    ) -> BacktestResult:
        """计算绩效指标"""
        if not equity_curve:
            return result

        # 权益曲线
        result.equity_curve = equity_curve

        # 总收益
        initial = self.config.initial_capital
        final = Decimal(str(equity_curve[-1]["portfolio_value"]))
        result.total_return = ((final - initial) / initial).quantize(Decimal("0.0001"))

        # 年化收益
        years = trading_days / 252 if trading_days > 0 else 1
        if years > 0:
            result.annualized_return = (
                (final / initial) ** (Decimal("1") / Decimal(str(years))) - Decimal("1")
            ).quantize(Decimal("0.0001"))

        # 最大回撤
        values = [e["portfolio_value"] for e in equity_curve]
        peak = values[0]
        max_dd = 0
        for v in values:
            if v > peak:
                peak = v
            dd = (peak - v) / peak
            if dd > max_dd:
                max_dd = dd
        result.max_drawdown = Decimal(str(max_dd)).quantize(Decimal("0.0001"))

        # 交易统计
        result.trades = trades
        sell_trades = [t for t in trades if t.trade_type == "SELL"]
        result.total_trades = len(sell_trades)

        if sell_trades:
            profits = [t.profit for t in sell_trades if t.profit and t.profit > 0]
            losses = [t.profit for t in sell_trades if t.profit and t.profit < 0]

            result.winning_trades = len(profits)
            result.losing_trades = len(losses)

            if result.total_trades > 0:
                result.win_rate = (
                    Decimal(str(result.winning_trades)) / Decimal(str(result.total_trades))
                ).quantize(Decimal("0.0001"))

            if profits:
                result.avg_profit = (
                    Decimal(str(sum(profits))) / Decimal(str(len(profits)))
                ).quantize(Decimal("0.01"))
            if losses:
                result.avg_loss = (Decimal(str(sum(losses))) / Decimal(str(len(losses)))).quantize(
                    Decimal("0.01")
                )

            if result.avg_loss != 0:
                result.profit_loss_ratio = (abs(result.avg_profit) / abs(result.avg_loss)).quantize(
                    Decimal("0.01")
                )

        return result
