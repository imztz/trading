"""
分析相关 Schema
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Any, List, Optional

from app.schemas.base import BaseSchema


class MAIndicators(BaseSchema):
    """移动平均线指标"""

    MA5: Optional[Decimal] = None
    MA10: Optional[Decimal] = None
    MA20: Optional[Decimal] = None
    MA60: Optional[Decimal] = None


class MACDIndicator(BaseSchema):
    """MACD指标"""

    DIF: Optional[Decimal] = None
    DEA: Optional[Decimal] = None
    MACD: Optional[Decimal] = None
    signal: Optional[str] = None
    signal_text: Optional[str] = None
    signal_type: Optional[str] = None


class KDJIndicator(BaseSchema):
    """KDJ指标"""

    K: Optional[Decimal] = None
    D: Optional[Decimal] = None
    J: Optional[Decimal] = None
    signal: Optional[str] = None
    signal_text: Optional[str] = None
    signal_type: Optional[str] = None


class RSIIndicator(BaseSchema):
    """RSI指标"""

    RSI6: Optional[Decimal] = None
    RSI12: Optional[Decimal] = None
    RSI24: Optional[Decimal] = None
    signal: Optional[str] = None
    signal_text: Optional[str] = None
    signal_type: Optional[str] = None


class BOLLIndicator(BaseSchema):
    """布林带指标"""

    UP: Optional[Decimal] = None
    MID: Optional[Decimal] = None
    LOW: Optional[Decimal] = None
    position: Optional[str] = None


class IndicatorsData(BaseSchema):
    """所有技术指标数据"""

    MA: Optional[MAIndicators] = None
    MACD: Optional[MACDIndicator] = None
    KDJ: Optional[KDJIndicator] = None
    RSI: Optional[RSIIndicator] = None
    BOLL: Optional[BOLLIndicator] = None


class IndicatorResponse(BaseSchema):
    """技术指标响应"""

    code: str
    date: Optional[date] = None
    indicators: IndicatorsData


class TrendData(BaseSchema):
    """趋势数据"""

    short_term: Optional[str] = None
    medium_term: Optional[str] = None
    long_term: Optional[str] = None


class SignalData(BaseSchema):
    """买卖信号数据"""

    type: str
    indicator: str
    description: str
    confidence: float


class TrendAnalysisResponse(BaseSchema):
    """趋势分析响应"""

    code: str
    trends: TrendData
    strength: int
    support_levels: List[Decimal]
    resistance_levels: List[Decimal]
    signals: List[SignalData]


class KeyLevels(BaseSchema):
    """关键价位"""

    support: Optional[Decimal] = None
    resistance: Optional[Decimal] = None


class AIAnalysisResponse(BaseSchema):
    """AI分析响应"""

    code: str
    summary: Optional[str] = None
    suggestion: Optional[str] = None
    risk_warning: Optional[str] = None
    key_levels: Optional[KeyLevels] = None
    generated_at: Optional[datetime] = None
    cached: Optional[bool] = False


class FullReportResponse(BaseSchema):
    """综合分析报告响应"""

    code: str
    name: Optional[str] = None
    date: Optional[date] = None

    # 行情数据
    price: Optional[Decimal] = None
    change_percent: Optional[Decimal] = None

    # 技术指标
    indicators: Optional[IndicatorsData] = None

    # 趋势分析
    trend: Optional[TrendData] = None
    strength: Optional[int] = None

    # AI分析
    ai_analysis: Optional[AIAnalysisResponse] = None


class MultiAgentAnalysisResponse(BaseSchema):
    """多智能体分析报告响应"""

    code: str
    name: Optional[str] = None
    current_price: Optional[float] = None
    change_percent: Optional[float] = None
    status: Optional[str] = None
    current_step: Optional[str] = None
    errors: Optional[List[str]] = None

    # 各团队报告
    technical_report: Optional[dict[str, Any]] = None
    fundamental_report: Optional[dict[str, Any]] = None
    sentiment_report: Optional[dict[str, Any]] = None
    news_report: Optional[dict[str, Any]] = None
    bull_case: Optional[str] = None
    bear_case: Optional[str] = None
    research_plan: Optional[dict[str, Any]] = None
    risk_assessment: Optional[dict[str, Any]] = None
    trader_proposal: Optional[dict[str, Any]] = None
    portfolio_decision: Optional[dict[str, Any]] = None
