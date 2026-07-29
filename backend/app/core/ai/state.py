"""多智能体分析状态."""

from dataclasses import dataclass, field
from typing import Any, Optional

from app.core.ai.schemas import InvestmentRecommendation, RiskAssessment, TechnicalAnalysisReport


@dataclass
class AgentState:
    """完整分析状态."""

    stock_code: str
    stock_name: str
    current_price: float
    change_percent: float

    # 分析师报告
    technical_report: Optional[TechnicalAnalysisReport] = None
    fundamental_report: Optional[dict[str, Any]] = None
    sentiment_report: Optional[dict[str, Any]] = None
    news_report: Optional[dict[str, Any]] = None

    # 研究团队
    bull_case: Optional[str] = None
    bear_case: Optional[str] = None
    research_plan: Optional[InvestmentRecommendation] = None

    # 风险管理
    risk_assessment: Optional[RiskAssessment] = None

    # 交易与投资组合
    trader_proposal: Optional[dict[str, Any]] = None
    portfolio_decision: Optional[InvestmentRecommendation] = None

    # 元信息
    status: str = "pending"
    current_step: str = ""
    errors: list[str] = field(default_factory=list)
