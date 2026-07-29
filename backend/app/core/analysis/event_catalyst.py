"""
事件催化分析器
"""

from datetime import datetime, timedelta
from typing import Any, Optional

from app.models.event import Event, EventStockImpact
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession


class EventCatalystAnalyzer:
    """事件催化分析器"""

    EVENT_TYPES = {
        "POLICY": "政策调整",
        "GEOPOLITICAL": "地缘政治",
        "ECONOMIC": "经济事件",
        "INDUSTRY": "行业事件",
        "COMPANY": "公司事件",
    }

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_event(
        self,
        event_type: str,
        title: str,
        content: str,
        source: str,
        affected_sectors: list[str],
        impact_level: str = "MEDIUM",
        sentiment: str = "NEUTRAL",
    ) -> Event:
        """创建事件记录"""
        event = Event(
            event_id=f"EVT{datetime.now().strftime('%Y%m%d%H%M%S')}",
            event_type=event_type,
            title=title,
            content=content,
            source=source,
            publish_time=datetime.now(),
            affected_sectors=",".join(affected_sectors),
            impact_level=impact_level,
            sentiment=sentiment,
        )
        self.db.add(event)
        await self.db.commit()
        return event

    async def get_recent_events(
        self,
        days: int = 7,
        event_type: Optional[str] = None,
        impact_level: Optional[str] = None,
    ) -> list[Event]:
        """获取近期事件"""
        start_date = datetime.now() - timedelta(days=days)

        query = select(Event).where(Event.publish_time >= start_date)

        if event_type:
            query = query.where(Event.event_type == event_type)
        if impact_level:
            query = query.where(Event.impact_level == impact_level)

        query = query.order_by(desc(Event.publish_time))

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def analyze_event_impact(
        self,
        event_id: str,
    ) -> dict[str, Any]:
        """分析事件对板块的影响"""
        result = await self.db.execute(select(Event).where(Event.event_id == event_id))
        event = result.scalar_one_or_none()

        if not event:
            return {"error": "事件不存在"}

        affected_sectors = event.affected_sectors.split(",") if event.affected_sectors else []

        # 查找历史类似事件
        result = await self.db.execute(
            select(Event)
            .where(Event.event_type == event.event_type)
            .where(Event.id != event.id)
            .order_by(desc(Event.publish_time))
            .limit(5)
        )
        historical_events = list(result.scalars().all())

        historical_similar = [
            {
                "event_id": e.event_id,
                "title": e.title,
                "publish_time": e.publish_time.isoformat(),
                "impact_level": e.impact_level,
            }
            for e in historical_events
        ]

        return {
            "event_id": event_id,
            "event_type": event.event_type,
            "title": event.title,
            "direct_impact_sectors": affected_sectors,
            "indirect_impact_sectors": [],
            "historical_similar": historical_similar,
            "expected_duration": event.expected_duration or "未知",
            "catalyst_strength": float(event.catalyst_strength) if event.catalyst_strength else 50,
            "sentiment": event.sentiment,
        }

    async def match_sector_with_events(
        self,
        sector_code: str,
        days: int = 30,
    ) -> list[dict[str, Any]]:
        """匹配板块相关事件"""
        start_date = datetime.now() - timedelta(days=days)

        result = await self.db.execute(
            select(Event)
            .where(Event.publish_time >= start_date)
            .where(Event.affected_sectors.like(f"%{sector_code}%"))
            .order_by(desc(Event.publish_time))
        )
        events = list(result.scalars().all())

        return [
            {
                "event_id": e.event_id,
                "title": e.title,
                "event_type": e.event_type,
                "publish_time": e.publish_time.isoformat(),
                "impact_level": e.impact_level,
                "sentiment": e.sentiment,
            }
            for e in events
        ]

    async def track_policy_events(self) -> list[dict[str, Any]]:
        """跟踪政策事件"""
        return await self.get_events_by_type("POLICY")

    async def track_geopolitical_events(self) -> list[dict[str, Any]]:
        """跟踪地缘政治事件"""
        return await self.get_events_by_type("GEOPOLITICAL")

    async def get_events_by_type(
        self,
        event_type: str,
        days: int = 30,
    ) -> list[dict[str, Any]]:
        """获取指定类型的事件"""
        events = await self.get_recent_events(days=days, event_type=event_type)

        return [
            {
                "event_id": e.event_id,
                "type": e.event_type,
                "title": e.title,
                "content": e.content[:200] + "..."
                if e.content and len(e.content) > 200
                else e.content,
                "publish_time": e.publish_time.isoformat(),
                "affected_sectors": e.affected_sectors.split(",") if e.affected_sectors else [],
                "impact_level": e.impact_level,
                "sentiment": e.sentiment,
            }
            for e in events
        ]

    async def calculate_event_impact_on_stock(
        self,
        event_id: str,
        stock_code: str,
    ) -> dict[str, Any]:
        """计算事件对个股的影响"""
        # 获取事件
        result = await self.db.execute(select(Event).where(Event.event_id == event_id))
        event = result.scalar_one_or_none()

        if not event:
            return {"error": "事件不存在"}

        # 获取影响记录
        impact_result = await self.db.execute(
            select(EventStockImpact)
            .where(EventStockImpact.event_id == event_id)
            .where(EventStockImpact.stock_code == stock_code)
        )
        impact: Optional[EventStockImpact] = impact_result.scalar_one_or_none()

        if impact:
            return {
                "stock_code": stock_code,
                "event_id": event_id,
                "impact_score": float(impact.impact_score) if impact.impact_score else 0,
                "price_change_1d": float(impact.price_change_1d) if impact.price_change_1d else 0,
                "price_change_3d": float(impact.price_change_3d) if impact.price_change_3d else 0,
                "price_change_5d": float(impact.price_change_5d) if impact.price_change_5d else 0,
                "correlation_type": impact.correlation_type,
            }

        return {
            "stock_code": stock_code,
            "event_id": event_id,
            "impact_score": 0,
            "message": "暂无影响数据",
        }
