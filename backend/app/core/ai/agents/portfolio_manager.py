"""投资组合经理."""
from typing import Any

from app.core.ai.agents.base import BaseAgent
from app.core.ai.prompts import DISCLAIMER
from app.core.ai.schemas import InvestmentRecommendation, KeyLevels


class PortfolioManager(BaseAgent):
    """投资组合经理，做出最终决策."""

    async def decide(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        research_plan: dict[str, Any],
        risk_assessment: dict[str, Any],
        trader_proposal: dict[str, Any],
        history_notes: str = "",
    ) -> InvestmentRecommendation:
        """生成最终投资决策."""
        prompt = self._build_prompt(
            stock_code,
            stock_name,
            current_price,
            research_plan,
            risk_assessment,
            trader_proposal,
            history_notes,
        )

        result = await self._generate_structured(prompt, InvestmentRecommendation)
        if result:
            return result

        return self._fallback_decision(research_plan, current_price)

    def _build_prompt(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        research_plan: dict[str, Any],
        risk_assessment: dict[str, Any],
        trader_proposal: dict[str, Any],
        history_notes: str = "",
    ) -> str:
        """构建提示词."""
        key_levels = research_plan.get("key_levels", {})
        return f"""你是投资组合经理，请综合研究计划、风险管理和交易提案做出最终决策，以JSON格式输出。

【股票】{stock_code} {stock_name}
当前价格：{current_price:.2f}

【历史经验】
{history_notes if history_notes else '无'}

【研究计划】{research_plan}

【风险评估】{risk_assessment}

【交易提案】{trader_proposal}

请输出以下JSON字段：
- rating: 最终评级（强烈买入/买入/观望/卖出/强烈卖出）
- summary: 执行摘要（100字以内）
- suggestion: 操作建议（50字以内）
- risk_warning: 风险提示（100字以内）
- key_levels: {{
    "support": {key_levels.get('support')},
    "resistance": {key_levels.get('resistance')}
  }}]
- time_horizon: 时间范围（短期/中期/长期）
- confidence: 置信度（0-100整数）

{DISCLAIMER}"""

    def _fallback_decision(
        self,
        research_plan: dict[str, Any],
        current_price: float,
    ) -> InvestmentRecommendation:
        """降级决策."""
        key_levels = research_plan.get("key_levels", {})
        return InvestmentRecommendation(
            rating=research_plan.get("rating", "观望"),
            summary=research_plan.get("summary", "自动化最终决策"),
            suggestion=research_plan.get("suggestion", "观望"),
            risk_warning=research_plan.get("risk_warning", "注意风险"),
            key_levels=KeyLevels(
                support=key_levels.get("support"),
                resistance=key_levels.get("resistance"),
            ),
            time_horizon=research_plan.get("time_horizon", "短期"),
            confidence=research_plan.get("confidence", 50),
        )
