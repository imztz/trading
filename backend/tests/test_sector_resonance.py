"""
板块共振分析模块测试
"""

from datetime import date
from decimal import Decimal
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import numpy as np
import pandas as pd
import pytest
from app.core.analysis.sector_resonance import SectorResonanceAnalyzer


@pytest.fixture
def mock_db() -> Any:
    """模拟数据库会话"""
    return AsyncMock()


@pytest.fixture
def analyzer(mock_db: Any) -> SectorResonanceAnalyzer:
    """创建分析器实例"""
    return SectorResonanceAnalyzer(mock_db)


class TestSectorResonanceAnalyzer:
    """测试板块共振分析器"""

    @pytest.mark.asyncio
    async def test_build_correlation_matrix_no_data(
        self, analyzer: SectorResonanceAnalyzer
    ) -> None:
        """测试无数据情况"""
        analyzer.get_sector_price_data = AsyncMock(  # type: ignore[method-assign]
            return_value=pd.DataFrame()
        )
        result = await analyzer.build_correlation_matrix(["BK001", "BK002"], "20d")

        assert "error" in result

    @pytest.mark.asyncio
    async def test_build_correlation_matrix_with_data(
        self, analyzer: SectorResonanceAnalyzer
    ) -> None:
        """测试有数据情况"""
        dates = pd.date_range(end="2026-07-27", periods=20, freq="D")
        df = pd.DataFrame(
            {
                "sector_code": ["BK001"] * 20 + ["BK002"] * 20,
                "trade_date": list(dates) * 2,
                "close_price": list(np.random.randn(20) + 100) + list(np.random.randn(20) + 200),
                "change_percent": list(np.random.randn(20) * 2) + list(np.random.randn(20) * 2),
            }
        )

        analyzer.get_sector_price_data = AsyncMock(return_value=df)  # type: ignore[method-assign]
        result = await analyzer.build_correlation_matrix(["BK001", "BK002"], "20d")

        assert "correlation_matrix" in result
        assert "period" in result

    @pytest.mark.asyncio
    async def test_detect_resonance(self, analyzer: SectorResonanceAnalyzer) -> None:
        """测试共振检测"""
        from app.models.sector import SectorDaily

        mock_data = [
            SectorDaily(
                sector_code="BK001", trade_date=date.today(), change_percent=Decimal("3.5")
            ),
            SectorDaily(
                sector_code="BK002", trade_date=date.today(), change_percent=Decimal("2.5")
            ),
            SectorDaily(
                sector_code="BK003", trade_date=date.today(), change_percent=Decimal("-1.0")
            ),
        ]

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = mock_data
        analyzer.db.execute = AsyncMock(return_value=mock_result)  # type: ignore[method-assign]

        result = await analyzer.detect_resonance("BK001", days=5)

        assert result["focus_sector"] == "BK001"
        assert "resonance_sectors" in result
        assert "is_leader" in result

    @pytest.mark.asyncio
    async def test_analyze_industry_chain(self, analyzer: SectorResonanceAnalyzer) -> None:
        """测试产业链分析"""
        result = await analyzer.analyze_industry_chain("新能源")

        assert result["industry"] == "新能源"
        assert "upstream" in result
        assert "downstream" in result

    @pytest.mark.asyncio
    async def test_detect_sector_clusters(self, analyzer: SectorResonanceAnalyzer) -> None:
        """测试板块集群检测"""
        from app.models.sector import SectorDaily

        mock_data = [
            SectorDaily(
                sector_code="BK001", trade_date=date.today(), change_percent=Decimal("3.5")
            ),
            SectorDaily(
                sector_code="BK002", trade_date=date.today(), change_percent=Decimal("4.0")
            ),
            SectorDaily(
                sector_code="BK003", trade_date=date.today(), change_percent=Decimal("5.0")
            ),
        ]

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = mock_data
        analyzer.db.execute = AsyncMock(return_value=mock_result)  # type: ignore[method-assign]

        result = await analyzer.detect_sector_clusters(days=3)

        assert isinstance(result, list)
