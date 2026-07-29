"""
事件催化分析模块测试
"""

from datetime import datetime
from decimal import Decimal
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
from app.core.analysis.event_catalyst import EventCatalystAnalyzer


@pytest.fixture
def mock_db() -> Any:
    """模拟数据库会话"""
    return AsyncMock()


@pytest.fixture
def analyzer(mock_db: Any) -> EventCatalystAnalyzer:
    """创建分析器实例"""
    return EventCatalystAnalyzer(mock_db)


class TestEventCatalystAnalyzer:
    """测试事件催化分析器"""

    @pytest.mark.asyncio
    async def test_create_event(self, analyzer: EventCatalystAnalyzer) -> None:
        """测试创建事件"""

        analyzer.db.add = MagicMock()  # type: ignore[method-assign]
        analyzer.db.commit = AsyncMock()  # type: ignore[method-assign]
        event = await analyzer.create_event(
            event_type="POLICY",
            title="测试政策",
            content="政策内容",
            source="测试来源",
            affected_sectors=["BK001", "BK002"],
            impact_level="HIGH",
            sentiment="POSITIVE",
        )

        assert event.event_type == "POLICY"
        assert event.title == "测试政策"
        assert event.impact_level == "HIGH"

    @pytest.mark.asyncio
    async def test_analyze_event_impact(self, analyzer: EventCatalystAnalyzer) -> None:
        """测试事件影响分析"""
        from app.models.event import Event

        mock_event = Event(
            event_id="EVT001",
            event_type="POLICY",
            title="测试政策",
            content="内容",
            source="来源",
            publish_time=datetime.now(),
            affected_sectors="BK001,BK002",
            impact_level="HIGH",
            sentiment="POSITIVE",
            catalyst_strength=Decimal("80"),
        )

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = mock_event
        analyzer.db.execute = AsyncMock(return_value=mock_result)  # type: ignore[method-assign]

        result = await analyzer.analyze_event_impact("EVT001")

        assert result["event_id"] == "EVT001"
        assert "direct_impact_sectors" in result
        assert "historical_similar" in result

    @pytest.mark.asyncio
    async def test_match_sector_with_events(self, analyzer: EventCatalystAnalyzer) -> None:
        """测试匹配板块相关事件"""
        from app.models.event import Event

        mock_event = Event(
            event_id="EVT001",
            event_type="POLICY",
            title="测试政策",
            content="内容",
            source="来源",
            publish_time=datetime.now(),
            affected_sectors="BK001,BK002",
            impact_level="HIGH",
            sentiment="POSITIVE",
            catalyst_strength=Decimal("80"),
        )

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_event]
        analyzer.db.execute = AsyncMock(return_value=mock_result)  # type: ignore[method-assign]

        result = await analyzer.match_sector_with_events("BK001", days=30)

        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]["event_id"] == "EVT001"


class TestEventModels:
    """测试事件模型"""

    def test_event_creation(self) -> None:
        """测试创建事件"""
        from app.models.event import Event

        event = Event(
            event_id="EVT001",
            event_type="POLICY",
            title="测试政策",
            content="政策内容",
            source="测试来源",
            publish_time=datetime.now(),
            impact_level="HIGH",
            sentiment="POSITIVE",
        )

        assert event.event_id == "EVT001"
        assert event.event_type == "POLICY"

    def test_event_stock_impact_creation(self) -> None:
        """测试创建事件个股影响"""
        from app.models.event import EventStockImpact

        impact = EventStockImpact(
            event_id="EVT001",
            stock_code="600519",
            impact_score=Decimal("85.5"),
            price_change_1d=Decimal("5.5"),
            correlation_type="DIRECT",
        )

        assert impact.event_id == "EVT001"
        assert impact.stock_code == "600519"
