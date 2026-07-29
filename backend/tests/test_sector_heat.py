"""
板块热点分析模块测试
"""

from datetime import date, timedelta
from decimal import Decimal
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
from app.core.analysis.sector_heat import SectorHeatAnalyzer


@pytest.fixture
def mock_db() -> Any:
    """模拟数据库会话"""
    return AsyncMock()


@pytest.fixture
def analyzer(mock_db: Any) -> SectorHeatAnalyzer:
    """创建分析器实例"""
    return SectorHeatAnalyzer(mock_db)


class TestSectorHeatAnalyzer:
    """测试板块热度分析器"""

    @pytest.mark.asyncio
    async def test_calculate_heat_score_no_data(self, analyzer: SectorHeatAnalyzer) -> None:
        """测试无数据情况"""
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        analyzer.db.execute = AsyncMock(return_value=mock_result)  # type: ignore[method-assign]

        result = await analyzer.calculate_heat_score("BK001")

        assert result["sector_code"] == "BK001"
        assert result["has_data"] is False

    @pytest.mark.asyncio
    async def test_calculate_heat_score_with_data(self, analyzer: SectorHeatAnalyzer) -> None:
        """测试有数据情况"""
        from app.models.sector import SectorDaily, SectorFlow

        mock_daily = SectorDaily(
            sector_code="BK001",
            trade_date=date.today(),
            change_percent=Decimal("15.5"),
            turnover_rate=Decimal("10.5"),
            volume_ratio=Decimal("5.5"),
            up_count=50,
            down_count=10,
            limit_up_count=5,
            heat_score=Decimal("85"),
            consecutive_up_days=3,
        )
        mock_flow = SectorFlow(
            sector_code="BK001",
            trade_date=date.today(),
            net_inflow=Decimal("1000.50"),
            main_net=Decimal("800.30"),
        )

        mock_daily_result = MagicMock()
        mock_daily_result.scalars.return_value.all.return_value = [mock_daily]
        mock_flow_result = MagicMock()
        mock_flow_result.scalars.return_value.all.return_value = [mock_flow]
        analyzer.db.execute = AsyncMock(  # type: ignore[method-assign]
            side_effect=[mock_daily_result, mock_flow_result]
        )

        result = await analyzer.calculate_heat_score("BK001")

        assert result["has_data"] is True
        assert result["sector_code"] == "BK001"
        assert "heat_score" in result
        assert result["is_hot"] is True

    @pytest.mark.asyncio
    async def test_detect_sector_rotation(self, analyzer: SectorHeatAnalyzer) -> None:
        """测试板块轮动检测"""
        from app.models.sector import SectorFlow

        mock_flows = [
            SectorFlow(sector_code="BK001", trade_date=date.today(), net_inflow=Decimal("100")),
            SectorFlow(
                sector_code="BK001",
                trade_date=date.today() - timedelta(days=1),
                net_inflow=Decimal("120"),
            ),
            SectorFlow(
                sector_code="BK001",
                trade_date=date.today() - timedelta(days=2),
                net_inflow=Decimal("110"),
            ),
            SectorFlow(sector_code="BK002", trade_date=date.today(), net_inflow=Decimal("-100")),
            SectorFlow(
                sector_code="BK002",
                trade_date=date.today() - timedelta(days=1),
                net_inflow=Decimal("-120"),
            ),
            SectorFlow(
                sector_code="BK002",
                trade_date=date.today() - timedelta(days=2),
                net_inflow=Decimal("-110"),
            ),
        ]

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = mock_flows
        analyzer.db.execute = AsyncMock(return_value=mock_result)  # type: ignore[method-assign]

        result = await analyzer.detect_sector_rotation()

        assert "rising_sectors" in result
        assert "falling_sectors" in result
        assert "rotation_pattern" in result

    @pytest.mark.asyncio
    async def test_get_hot_sectors(self, analyzer: SectorHeatAnalyzer) -> None:
        """测试获取热点板块"""
        from app.models.sector import SectorDaily

        mock_sectors = [
            SectorDaily(
                sector_code="BK001",
                trade_date=date.today(),
                heat_score=Decimal("85"),
            ),
            SectorDaily(
                sector_code="BK002",
                trade_date=date.today(),
                heat_score=Decimal("75"),
            ),
        ]

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = mock_sectors
        analyzer.db.execute = AsyncMock(return_value=mock_result)  # type: ignore[method-assign]

        result = await analyzer.get_hot_sectors(days=5, top_n=10)

        assert isinstance(result, list)
        assert len(result) == 2


class TestSectorModels:
    """测试板块模型"""

    def test_sector_creation(self) -> None:
        """测试创建板块"""
        from app.models.sector import Sector

        sector = Sector(
            sector_code="BK001",
            sector_name="白酒",
            sector_type="industry",
        )

        assert sector.sector_code == "BK001"
        assert sector.sector_name == "白酒"

    def test_sector_daily_creation(self) -> None:
        """测试创建板块日线数据"""
        from app.models.sector import SectorDaily

        daily = SectorDaily(
            sector_code="BK001",
            trade_date=date.today(),
            change_percent=Decimal("2.5"),
            turnover_rate=Decimal("5.0"),
        )

        assert daily.sector_code == "BK001"
        assert daily.change_percent == Decimal("2.5")

    def test_sector_flow_creation(self) -> None:
        """测试创建板块资金流向"""
        from app.models.sector import SectorFlow

        flow = SectorFlow(
            sector_code="BK001",
            trade_date=date.today(),
            net_inflow=Decimal("1000.50"),
            main_net=Decimal("800.30"),
        )

        assert flow.sector_code == "BK001"
        assert flow.net_inflow == Decimal("1000.50")
