"""研究经理."""
from typing import Any

from app.core.ai.agents.base import BaseAgent
from app.core.ai.prompts import DISCLAIMER
from app.core.ai.schemas import InvestmentRecommendation, KeyLevels


class ResearchManager(BaseAgent):
    """研究经理，综合多空观点生成投资计划."""

    async def synthesize(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        technical_report: dict[str, Any],
        fundamental_report: dict[str, Any],
        sentiment_report: dict[str, Any],
        news_report: dict[str, Any],
        bull_case: str,
        bear_case: str,
    ) -> InvestmentRecommendation:
        """综合生成投资建议."""
        prompt = self._build_prompt(
            stock_code,
            stock_name,
            current_price,
            technical_report,
            fundamental_report,
            sentiment_report,
            news_report,
            bull_case,
            bear_case,
        )

        result = await self._generate_structured(prompt, InvestmentRecommendation)
        if result:
            return result

        return self._fallback_recommendation(technical_report, fundamental_report, current_price)

    def _build_prompt(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        technical_report: dict[str, Any],
        fundamental_report: dict[str, Any],
        sentiment_report: dict[str, Any],
        news_report: dict[str, Any],
        bull_case: str,
        bear_case: str,
    ) -> str:
        """构建提示词."""
        tech_levels = technical_report.get("key_levels", {})
        return f"""你是研究经理，请综合以下多空分析生成投资建议，以JSON格式输出。

【股票】{stock_code} {stock_name}
当前价格：{current_price:.2f}

【技术面】{technical_report}

【基本面】{fundamental_report}

【情绪面】{sentiment_report}

【新闻事件】{news_report}

【看涨案例】{bull_case}

【看跌案例】{bear_case}

请输出以下JSON字段：
- rating: 评级（强烈买入/买入/观望/卖出/强烈卖出）
- summary: 综合综述（100字以内）
- suggestion: 操作建议（50字以内）
- risk_warning: 风险提示（100字以内）
- key_levels: {{
    "support": {tech_levels.get('support')},
    "resistance": {tech_levels.get('resistance')}
  }}]
- time_horizon: 时间范围（短期/中期/长期）
- confidence: 置信度（0-100整数）

{DISCLAIMER}"""

    def _fallback_recommendation(
        self,
        technical_report: dict[str, Any],
        fundamental_report: dict[str, Any],
        current_price: float,
    ) -> InvestmentRecommendation:
        """降级建议."""
        tech_levels = technical_report.get("key_levels", {})
        fund_score = fundamental_report.get("score", 50)

        if fund_score >= 70:
            rating = "买入"
        elif fund_score >= 50:
            rating = "观望"
        else:
            rating = "卖出"

        return InvestmentRecommendation(
            rating=rating,
            summary="基于技术面和基本面的综合自动化评估",
            suggestion="观望" if rating == "观望" else rating,
            risk_warning="数据有限，建议结合更多信息决策",
            key_levels=KeyLevels(
                support=tech_levels.get("support"),
                resistance=tech_levels.get("resistance"),
            ),
            time_horizon="短期",
            confidence=50,
        )
