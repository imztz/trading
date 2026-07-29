"""
量价配合分析模块测试
"""

from typing import Any
from unittest.mock import AsyncMock

import numpy as np
import pandas as pd
import pytest
from app.core.analysis.volume_price import VolumePriceAnalyzer


@pytest.fixture
def mock_db() -> Any:
    """模拟数据库会话"""
    return AsyncMock()


@pytest.fixture
def analyzer(mock_db: Any) -> VolumePriceAnalyzer:
    """创建分析器实例"""
    return VolumePriceAnalyzer(mock_db)


class TestVolumePriceAnalyzer:
    """测试量价配合分析器"""

    @pytest.mark.asyncio
    async def test_analyze_volume_price_relationship_no_data(
        self, analyzer: VolumePriceAnalyzer
    ) -> None:
        """测试无数据情况"""
        analyzer.get_stock_data = AsyncMock(  # type: ignore[method-assign]
            return_value=pd.DataFrame()
        )
        result = await analyzer.analyze_volume_price_relationship("600519")

        assert "error" in result

    @pytest.mark.asyncio
    async def test_analyze_volume_price_relationship_with_data(
        self, analyzer: VolumePriceAnalyzer
    ) -> None:
        """测试有数据情况"""
        dates = pd.date_range(end="2026-07-27", periods=20, freq="D")
        df = pd.DataFrame(
            {
                "trade_date": dates,
                "open": np.random.randn(20) + 100,
                "high": np.random.randn(20) + 102,
                "low": np.random.randn(20) + 98,
                "close": np.random.randn(20) + 101,
                "volume": np.random.randint(1000000, 5000000, 20),
                "amount": np.random.randint(10000000, 50000000, 20),
                "turnover_rate": np.random.rand(20) * 5,
            }
        )

        analyzer.get_stock_data = AsyncMock(return_value=df)  # type: ignore[method-assign]
        result = await analyzer.analyze_volume_price_relationship("600519")

        assert result["stock_code"] == "600519"
        assert "pattern" in result
        assert "pattern_name" in result
        assert "health_score" in result

    @pytest.mark.asyncio
    async def test_detect_divergence_no_data(self, analyzer: VolumePriceAnalyzer) -> None:
        """测试背离检测 - 无数据"""
        analyzer.get_stock_data = AsyncMock(  # type: ignore[method-assign]
            return_value=pd.DataFrame()
        )
        result = await analyzer.detect_divergence("600519")

        assert "error" in result

    @pytest.mark.asyncio
    async def test_detect_divergence_with_data(self, analyzer: VolumePriceAnalyzer) -> None:
        """测试背离检测 - 有数据"""
        dates = pd.date_range(end="2026-07-27", periods=30, freq="D")
        df = pd.DataFrame(
            {
                "trade_date": dates,
                "open": np.random.randn(30) + 100,
                "high": np.random.randn(30) + 102,
                "low": np.random.randn(30) + 98,
                "close": np.random.randn(30) + 101,
                "volume": np.random.randint(1000000, 5000000, 30),
                "amount": np.random.randint(10000000, 50000000, 30),
                "turnover_rate": np.random.rand(30) * 5,
            }
        )

        analyzer.get_stock_data = AsyncMock(return_value=df)  # type: ignore[method-assign]
        result = await analyzer.detect_divergence("600519")

        assert result["stock_code"] == "600519"
        assert "divergence_type" in result
        assert result["divergence_type"] in ["NONE", "TOP", "BOTTOM"]

    def test_identify_pattern(self, analyzer: VolumePriceAnalyzer) -> None:
        """测试量价形态识别"""
        pattern = analyzer._identify_pattern("UP", "UP", 2.5)
        assert pattern == "VOLUME_PRICE_RISE"

        pattern = analyzer._identify_pattern("UP", "DOWN", 10.5)
        assert pattern == "LIMIT_UP_SHRINK"

    def test_describe_relationship(self, analyzer: VolumePriceAnalyzer) -> None:
        """测试关系描述"""
        desc = analyzer._describe_relationship("VOLUME_PRICE_RISE")
        assert "配合良好" in desc

    def test_calculate_health_score(self, analyzer: VolumePriceAnalyzer) -> None:
        """测试健康度评分"""
        dates = pd.date_range(end="2026-07-27", periods=20, freq="D")
        df = pd.DataFrame(
            {
                "trade_date": dates,
                "open": np.random.randn(20) + 100,
                "high": np.random.randn(20) + 102,
                "low": np.random.randn(20) + 98,
                "close": np.random.randn(20) + 101,
                "volume": np.random.randint(1000000, 5000000, 20),
                "amount": np.random.randint(10000000, 50000000, 20),
                "turnover_rate": np.random.rand(20) * 5,
            }
        )

        score = analyzer._calculate_health_score(df)

        assert 0 <= score <= 100


class TestVolumePricePatterns:
    """测试量价形态常量"""

    def test_patterns_defined(self) -> None:
        """测试形态定义"""
        from app.core.analysis.volume_price import VolumePriceAnalyzer

        assert "VOLUME_PRICE_RISE" in VolumePriceAnalyzer.PATTERNS
        assert "VOLUME_PRICE_FALL" in VolumePriceAnalyzer.PATTERNS
        assert "LIMIT_UP_SHRINK" in VolumePriceAnalyzer.PATTERNS
