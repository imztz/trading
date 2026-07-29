"""基本面指标计算."""

from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class FundamentalMetrics:
    """基本面指标."""

    code: str
    name: str
    pe_ttm: Optional[float] = None
    pb: Optional[float] = None
    roe: Optional[float] = None
    gross_margin: Optional[float] = None
    net_margin: Optional[float] = None
    revenue_growth: Optional[float] = None
    profit_growth: Optional[float] = None
    debt_ratio: Optional[float] = None
    score: int = 50
    risk_flags: Optional[list[str]] = None

    def __post_init__(self) -> None:
        if self.risk_flags is None:
            self.risk_flags = []


class FundamentalAnalyzer:
    """基本面分析器."""

    @staticmethod
    def analyze(fundamentals: dict[str, Any]) -> FundamentalMetrics:
        """分析基本面数据并打分.

        Args:
            fundamentals: 来自数据供应商的基本面数据字典

        Returns:
            FundamentalMetrics
        """
        metrics = FundamentalMetrics(
            code=fundamentals.get("code", ""),
            name=fundamentals.get("name", ""),
            pe_ttm=fundamentals.get("pe_ttm"),
            pb=fundamentals.get("pb"),
            roe=fundamentals.get("roe"),
            gross_margin=fundamentals.get("gross_margin"),
            net_margin=fundamentals.get("net_margin"),
            revenue_growth=fundamentals.get("revenue_growth"),
            profit_growth=fundamentals.get("profit_growth"),
            debt_ratio=fundamentals.get("debt_ratio"),
        )

        score = 50
        risk_flags = []

        if metrics.pe_ttm is not None:
            if metrics.pe_ttm < 0:
                risk_flags.append("市盈率为负，公司可能亏损")
                score -= 15
            elif metrics.pe_ttm > 50:
                risk_flags.append("市盈率较高，估值偏贵")
                score -= 10
            elif metrics.pe_ttm < 15:
                score += 10

        if metrics.pb is not None:
            if metrics.pb < 0:
                risk_flags.append("市净率为负")
                score -= 10
            elif metrics.pb > 5:
                risk_flags.append("市净率较高")
                score -= 5
            elif metrics.pb < 1:
                score += 5

        if metrics.roe is not None:
            if metrics.roe > 15:
                score += 10
            elif metrics.roe < 5:
                risk_flags.append("ROE较低，盈利能力弱")
                score -= 10

        if metrics.debt_ratio is not None and metrics.debt_ratio > 70:
            risk_flags.append("资产负债率较高")
            score -= 10

        if metrics.revenue_growth is not None and metrics.revenue_growth < -20:
            risk_flags.append("营收大幅下滑")
            score -= 10

        if metrics.profit_growth is not None and metrics.profit_growth < -30:
            risk_flags.append("利润大幅下滑")
            score -= 10

        metrics.score = max(0, min(100, score))
        metrics.risk_flags = risk_flags
        return metrics
