"""
资金流向分析模块测试
"""

from datetime import date
from decimal import Decimal
from typing import Any
from unittest.mock import AsyncMock

import pytest
from app.core.analysis.capital_flow import CapitalFlowAnalyzer


@pytest.fixture
def mock_db() -> Any:
    """模拟数据库会话"""
    return AsyncMock()


@pytest.fixture
def analyzer(mock_db: Any) -> CapitalFlowAnalyzer:
    """创建分析器实例"""
    return CapitalFlowAnalyzer(mock_db)


class TestCapitalFlowAnalyzer:
    """测试资金流向分析器"""

    @pytest.mark.asyncio
    async def test_analyze_stock_flow_no_data(self, analyzer: CapitalFlowAnalyzer) -> None:
        """测试无数据情况"""
        analyzer.get_stock_flow = AsyncMock(return_value=[])  # type: ignore[method-assign]
        result = await analyzer.analyze_stock_flow("600519", days=20)

        assert result["stock_code"] == "600519"
        assert result["has_data"] is False
        assert "message" in result

    @pytest.mark.asyncio
    async def test_analyze_stock_flow_with_data(self, analyzer: CapitalFlowAnalyzer) -> None:
        """测试有数据情况"""
        from app.models.capital_flow import CapitalFlow

        mock_flow = CapitalFlow(
            stock_code="600519",
            trade_date=date.today(),
            main_inflow=Decimal("1000000"),
            main_outflow=Decimal("500000"),
            main_net=Decimal("500000"),
            retail_inflow=Decimal("200000"),
            retail_outflow=Decimal("300000"),
            retail_net=Decimal("-100000"),
            large_net=Decimal("300000"),
            medium_net=Decimal("100000"),
            small_net=Decimal("100000"),
            intensity=Decimal("0.05"),
        )

        analyzer.get_stock_flow = AsyncMock(return_value=[mock_flow])  # type: ignore[method-assign]
        result = await analyzer.analyze_stock_flow("600519")

        assert result["has_data"] is True
        assert result["stock_code"] == "600519"
        assert "main_force" in result
        assert "trend" in result
        assert result["signal"] in [
            "NEUTRAL",
            "INFLOW",
            "OUTFLOW",
            "STRONG_INFLOW",
            "STRONG_OUTFLOW",
        ]

    def test_calculate_flow_intensity(self, analyzer: CapitalFlowAnalyzer) -> None:
        """测试资金强度计算"""
        result = analyzer.calculate_flow_intensity(
            Decimal("1000000"),
            Decimal("10000000"),
        )
        assert result == Decimal("0.1")

    def test_calculate_flow_intensity_zero_turnover(self, analyzer: CapitalFlowAnalyzer) -> None:
        """测试成交额为0的情况"""
        result = analyzer.calculate_flow_intensity(
            Decimal("1000000"),
            Decimal("0"),
        )
        assert result == Decimal("0")


class TestCapitalFlowModels:
    """测试资金流向模型"""

    def test_capital_flow_creation(self) -> None:
        """测试创建资金流向记录"""
        from app.models.capital_flow import CapitalFlow

        flow = CapitalFlow(
            stock_code="600519",
            trade_date=date.today(),
            main_net=Decimal("500000"),
            retail_net=Decimal("-100000"),
        )

        assert flow.stock_code == "600519"
        assert flow.main_net == Decimal("500000")

    def test_calculate_intensity_function(self) -> None:
        """测试资金强度计算函数"""
        from app.models.capital_flow import calculate_intensity

        result = calculate_intensity(Decimal("1000000"), Decimal("10000000"))
        assert result is not None
        assert result == Decimal("0.1")

    def test_calculate_intensity_with_none(self) -> None:
        """测试传入None的情况"""
        from app.models.capital_flow import calculate_intensity

        result = calculate_intensity(None, Decimal("10000000"))
        assert result is None
