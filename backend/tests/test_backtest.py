"""
策略回测模块测试
"""

from datetime import date
from decimal import Decimal
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import numpy as np
import pandas as pd
import pytest
from app.core.analysis.backtest.engine import BacktestConfig, BacktestEngine, Trade
from app.core.analysis.backtest.strategies.breakout import BreakoutStrategy
from app.core.analysis.backtest.strategies.capital_flow import CapitalFlowStrategy
from app.core.analysis.backtest.strategies.ma_cross import MACrossStrategy


@pytest.fixture
def mock_db() -> Any:
    """模拟数据库会话"""
    return AsyncMock()


@pytest.fixture
def config() -> BacktestConfig:
    """回测配置"""
    return BacktestConfig(
        initial_capital=Decimal("100000"),
        commission=Decimal("0.0003"),
        slippage=Decimal("0.001"),
    )


@pytest.fixture
def engine(mock_db: Any, config: BacktestConfig) -> BacktestEngine:
    """创建回测引擎"""
    return BacktestEngine(mock_db, config)


class TestBacktestEngine:
    """测试回测引擎"""

    def test_backtest_config_creation(self) -> None:
        """测试配置创建"""
        config = BacktestConfig()
        assert config.initial_capital == Decimal("100000")
        assert config.commission == Decimal("0.0003")

    def test_trade_creation(self) -> None:
        """测试交易记录创建"""
        trade = Trade(
            stock_code="600519",
            trade_type="BUY",
            trade_date=date.today(),
            price=Decimal("1000"),
            volume=100,
            amount=Decimal("100000"),
            commission=Decimal("30"),
            position_after=100,
        )

        assert trade.stock_code == "600519"
        assert trade.trade_type == "BUY"

    @pytest.mark.asyncio
    async def test_fetch_data(self, engine: BacktestEngine) -> None:
        """测试数据获取"""
        from app.models.stock import StockDailyData

        mock_data = [
            StockDailyData(
                stock_code="600519",
                trade_date=date(2026, 7, 1),
                open_price=Decimal("100"),
                high_price=Decimal("102"),
                low_price=Decimal("99"),
                close_price=Decimal("101"),
                volume=1000000,
            ),
            StockDailyData(
                stock_code="600519",
                trade_date=date(2026, 7, 2),
                open_price=Decimal("101"),
                high_price=Decimal("103"),
                low_price=Decimal("100"),
                close_price=Decimal("102"),
                volume=1200000,
            ),
        ]

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = mock_data
        engine.db.execute = AsyncMock(return_value=mock_result)  # type: ignore[method-assign]

        df = await engine.fetch_data("600519", date(2026, 7, 1), date(2026, 7, 2))

        assert not df.empty
        assert len(df) == 2

    def test_calculate_indicators(self, engine: BacktestEngine) -> None:
        """测试指标计算"""
        dates = pd.date_range(end="2026-07-27", periods=30, freq="D")
        df = pd.DataFrame(
            {
                "date": dates,
                "open": np.random.randn(30) + 100,
                "high": np.random.randn(30) + 102,
                "low": np.random.randn(30) + 98,
                "close": np.random.randn(30) + 101,
                "volume": np.random.randint(1000000, 5000000, 30),
            }
        )

        result = engine.calculate_indicators(df)

        assert "short_ma" in result.columns
        assert "long_ma" in result.columns
        assert "high_20" in result.columns
        assert "low_20" in result.columns


class TestStrategies:
    """测试策略"""

    def test_ma_cross_strategy_initialization(self) -> None:
        """测试均线策略初始化"""
        strategy = MACrossStrategy({"short_window": 5, "long_window": 20})
        assert strategy.short_window == 5
        assert strategy.long_window == 20

    def test_ma_cross_strategy_should_buy(self) -> None:
        """测试均线策略买入信号"""
        strategy = MACrossStrategy()

        from app.core.analysis.backtest.strategies.base import Context

        context = Context(stock_code="600519", current_date="2026-07-27")

        data = pd.Series(
            {
                "short_ma": 105.0,
                "long_ma": 100.0,
                "close": 106.0,
            }
        )

        result = strategy.should_buy(context, data)
        assert result is True

    def test_breakout_strategy_initialization(self) -> None:
        """测试突破策略初始化"""
        strategy = BreakoutStrategy({"lookback": 20, "breakout_pct": 0.02})
        assert strategy.lookback == 20
        assert strategy.breakout_pct == 0.02

    def test_capital_flow_strategy_initialization(self) -> None:
        """测试资金流向策略初始化"""
        strategy = CapitalFlowStrategy({"inflow_days": 3, "threshold": 1000000})
        assert strategy.inflow_days == 3
        assert strategy.threshold == 1000000


class TestBacktestStrategiesModels:
    """测试策略模型"""

    def test_strategy_creation(self) -> None:
        """测试创建策略"""
        from app.models.strategy import Strategy

        strategy = Strategy(
            user_id=1,
            name="测试策略",
            strategy_type="ma_cross",
            initial_capital=Decimal("100000"),
        )

        assert strategy.name == "测试策略"
        assert strategy.strategy_type == "ma_cross"

    def test_backtest_result_creation(self) -> None:
        """测试创建回测结果"""
        from app.models.strategy import BacktestResult

        result = BacktestResult(
            strategy_id=1,
            start_date=date(2026, 1, 1),
            end_date=date(2026, 6, 30),
            stock_codes="600519",
            total_return=Decimal("0.15"),
            annualized_return=Decimal("0.30"),
            max_drawdown=Decimal("0.05"),
            win_rate=Decimal("0.65"),
            total_trades=20,
            winning_trades=13,
            losing_trades=7,
        )

        assert result.strategy_id == 1
        assert result.total_return == Decimal("0.15")
