"""
事件催化 Schema
"""

from typing import Any

from pydantic import BaseModel


class EventResponse(BaseModel):
    """事件响应"""

    event_id: str
    event_type: str
    title: str
    content: str | None
    summary: str | None
    source: str
    source_url: str | None
    publish_time: str
    affected_sectors: list[str]
    affected_stocks: list[str]
    impact_level: str
    sentiment: str
    expected_duration: str | None
    catalyst_strength: float | None


class EventImpactResponse(BaseModel):
    """事件影响响应"""

    event_id: str
    event_type: str
    title: str
    direct_impact_sectors: list[str]
    indirect_impact_sectors: list[str]
    historical_similar: list[dict[str, Any]]
    expected_duration: str
    catalyst_strength: float
    sentiment: str


class EventStockImpactResponse(BaseModel):
    """事件个股影响响应"""

    stock_code: str
    event_id: str
    impact_score: float
    price_change_1d: float
    price_change_3d: float
    price_change_5d: float
    correlation_type: str


class SectorEventsResponse(BaseModel):
    """板块事件响应"""

    event_id: str
    title: str
    event_type: str
    publish_time: str
    impact_level: str
    sentiment: str
