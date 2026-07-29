"""
资金流向 Schema
"""

from datetime import date
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict


class CapitalFlowResponse(BaseModel):
    """资金流向响应"""

    model_config = ConfigDict(from_attributes=True)

    stock_code: str
    trade_date: date
    main_inflow: Decimal | None
    main_outflow: Decimal | None
    main_net: Decimal | None
    retail_inflow: Decimal | None
    retail_outflow: Decimal | None
    retail_net: Decimal | None
    large_net: Decimal | None
    medium_net: Decimal | None
    small_net: Decimal | None
    net_1d: Decimal | None
    net_3d: Decimal | None
    net_5d: Decimal | None
    intensity: Decimal | None


class StockFlowAnalysisResponse(BaseModel):
    """个股资金流向分析响应"""

    stock_code: str
    has_data: bool
    latest_date: str | None = None
    main_force: dict[str, Any]
    retail: dict[str, Any]
    orders: dict[str, Any]
    trend: dict[str, Any]
    signal: str
    intensity: float
    message: str | None = None


class SectorFlowRankingResponse(BaseModel):
    """板块资金流向排名响应"""

    rank: int
    sector_name: str
    change_pct: float
    net_inflow: float
    main_force_pct: float


class SectorFlowAnalysisResponse(BaseModel):
    """板块资金流向分析响应"""

    sector_code: str
    has_data: bool
    period: str
    total_net_inflow: float
    daily_average: float
    consecutive_inflow_days: int | None
    message: str | None = None
