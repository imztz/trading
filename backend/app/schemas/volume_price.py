"""
量价配合 Schema
"""

from typing import Any

from pydantic import BaseModel


class VolumePriceResponse(BaseModel):
    """量价关系响应"""

    stock_code: str
    pattern: str
    pattern_name: str
    price_trend: str
    volume_trend: str
    latest_volume: int
    latest_price: float
    volume_vs_avg: float
    health_score: int
    relationship: str


class DivergenceResponse(BaseModel):
    """背离检测响应"""

    stock_code: str
    has_divergence: bool
    divergence_type: str
    strength: int
    description: str


class ChipDistributionResponse(BaseModel):
    """筹码分布响应"""

    stock_code: str
    concentration: float
    main_cost_zone: dict[str, Any]
    avg_turnover_rate: float
