"""
板块分析 Schema
"""

from typing import Any

from pydantic import BaseModel


class SectorHeatResponse(BaseModel):
    """板块热度响应"""

    sector_code: str
    has_data: bool
    heat_score: float
    price_momentum: float
    turnover_rate: float
    volume_ratio: float
    fund_inflow_rank: int
    consecutive_up_days: int
    up_count: int
    down_count: int
    limit_up_count: int
    is_hot: bool
    leading_stocks: list[str]
    message: str | None = None


class SectorRotationResponse(BaseModel):
    """板块轮动响应"""

    rising_sectors: list[dict[str, Any]]
    falling_sectors: list[dict[str, Any]]
    rotation_pattern: str
    emerging_hot: list[dict[str, Any]]


class HotSectorResponse(BaseModel):
    """热点板块响应"""

    sector_code: str
    avg_heat_score: float
    hot_days: int


class SectorRankingResponse(BaseModel):
    """板块排名响应"""

    sector_code: str
    change_percent: float
    turnover_rate: float
    volume_ratio: float
    up_count: int
    down_count: int
    limit_up_count: int


class SectorResonanceResponse(BaseModel):
    """板块共振响应"""

    focus_sector: str
    focus_change: float
    resonance_sectors: list[dict[str, Any]]
    resonance_count: int
    resonance_type: str
    is_leader: bool
    leader_sector: str


class IndustryChainResponse(BaseModel):
    """产业链响应"""

    industry: str
    upstream: list[str]
    downstream: list[str]
    linkage_strength: dict[str, Any]
    synchronization: float


class SectorClusterResponse(BaseModel):
    """板块集群响应"""

    date: str
    sectors: list[str]
    count: int
