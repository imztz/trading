"""
事件催化 API
"""


from app.core.analysis.event_catalyst import EventCatalystAnalyzer
from app.db.connection import get_db
from app.schemas.event import (
    EventImpactResponse,
    EventResponse,
    EventStockImpactResponse,
    SectorEventsResponse,
)
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.get("/recent")
async def get_recent_events(
    days: int = 7,
    event_type: str | None = None,
    impact_level: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[EventResponse]:
    """获取近期事件"""
    analyzer = EventCatalystAnalyzer(db)
    events = await analyzer.get_recent_events(days, event_type, impact_level)
    return [
        EventResponse(
            event_id=e.event_id,
            event_type=e.event_type,
            title=e.title,
            content=e.content,
            summary=e.summary,
            source=e.source,
            source_url=e.source_url,
            publish_time=e.publish_time.isoformat(),
            affected_sectors=e.affected_sectors.split(",") if e.affected_sectors else [],
            affected_stocks=e.affected_stocks.split(",") if e.affected_stocks else [],
            impact_level=e.impact_level,
            sentiment=e.sentiment,
            expected_duration=e.expected_duration,
            catalyst_strength=float(e.catalyst_strength) if e.catalyst_strength else None,
        )
        for e in events
    ]


@router.get("/impact/{event_id}", response_model=EventImpactResponse)
async def get_event_impact(
    event_id: str,
    db: AsyncSession = Depends(get_db),
) -> EventImpactResponse:
    """获取事件影响分析"""
    analyzer = EventCatalystAnalyzer(db)
    result = await analyzer.analyze_event_impact(event_id)
    return EventImpactResponse(**result)


@router.get("/sector/{sector_code}", response_model=list[SectorEventsResponse])
async def get_sector_events(
    sector_code: str,
    days: int = 30,
    db: AsyncSession = Depends(get_db),
) -> list[SectorEventsResponse]:
    """获取板块相关事件"""
    analyzer = EventCatalystAnalyzer(db)
    result = await analyzer.match_sector_with_events(sector_code, days)
    return [SectorEventsResponse(**item) for item in result]


@router.get("/stock-impact/{event_id}/{stock_code}", response_model=EventStockImpactResponse)
async def get_event_stock_impact(
    event_id: str,
    stock_code: str,
    db: AsyncSession = Depends(get_db),
) -> EventStockImpactResponse:
    """获取事件对个股的影响"""
    analyzer = EventCatalystAnalyzer(db)
    result = await analyzer.calculate_event_impact_on_stock(event_id, stock_code)
    return EventStockImpactResponse(**result)


@router.get("/policy")
async def get_policy_events(
    days: int = 30,
    db: AsyncSession = Depends(get_db),
) -> list[EventResponse]:
    """获取政策事件"""
    analyzer = EventCatalystAnalyzer(db)
    events = await analyzer.track_policy_events()
    return [
        EventResponse(
            event_id=e["event_id"],
            event_type=e["type"],
            title=e["title"],
            content=e["content"],
            summary=None,
            source="",
            source_url=None,
            publish_time=e["publish_time"],
            affected_sectors=e["affected_sectors"],
            affected_stocks=[],
            impact_level=e["impact_level"],
            sentiment=e["sentiment"],
            expected_duration=None,
            catalyst_strength=None,
        )
        for e in events
    ]


@router.get("/geopolitical")
async def get_geopolitical_events(
    days: int = 30,
    db: AsyncSession = Depends(get_db),
) -> list[EventResponse]:
    """获取地缘政治事件"""
    analyzer = EventCatalystAnalyzer(db)
    events = await analyzer.track_geopolitical_events()
    return [
        EventResponse(
            event_id=e["event_id"],
            event_type=e["type"],
            title=e["title"],
            content=e["content"],
            summary=None,
            source="",
            source_url=None,
            publish_time=e["publish_time"],
            affected_sectors=e["affected_sectors"],
            affected_stocks=[],
            impact_level=e["impact_level"],
            sentiment=e["sentiment"],
            expected_duration=None,
            catalyst_strength=None,
        )
        for e in events
    ]
