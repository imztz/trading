"""交易员."""
from typing import Any

from app.core.ai.agents.base import BaseAgent
from app.core.ai.prompts import DISCLAIMER


class Trader(BaseAgent):
    """交易员，将投资计划转化为具体交易提案."""

    async def propose(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        research_plan: dict[str, Any],
        risk_assessment: dict[str, Any],
    ) -> dict[str, Any]:
        """生成交易提案."""
        prompt = self._build_prompt(
            stock_code,
            stock_name,
            current_price,
            research_plan,
            risk_assessment,
        )

        response = await self._call_llm(prompt)
        if response:
            import json

            json_str = self._extract_json(response)
            if json_str:
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    pass

        return self._fallback_proposal(current_price, research_plan, risk_assessment)

    def _build_prompt(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        research_plan: dict[str, Any],
        risk_assessment: dict[str, Any],
    ) -> str:
        """构建提示词."""
        research_plan.get("key_levels", {})
        return f"""你是交易员，请将以下投资计划转化为具体交易提案，以JSON格式输出。

【股票】{stock_code} {stock_name}
当前价格：{current_price:.2f}

【投资计划】{research_plan}

【风险评估】{risk_assessment}

请输出以下JSON字段：
- action: 行动（买入/持有/卖出）
- reason: 理由（100字以内）
- entry_price: 建议入场价（数值）
- stop_loss: 止损价（数值）
- position_size: 建议仓位比例（如10%、30%）

{DISCLAIMER}"""

    def _fallback_proposal(
        self,
        current_price: float,
        research_plan: dict[str, Any],
        risk_assessment: dict[str, Any],
    ) -> dict[str, Any]:
        """降级提案."""
        research_plan.get("key_levels", {})
        rating = research_plan.get("rating", "观望")
        stop_loss = risk_assessment.get("stop_loss_suggestion")

        if rating in ["买入", "强烈买入"]:
            action = "买入"
        elif rating in ["卖出", "强烈卖出"]:
            action = "卖出"
        else:
            action = "持有"

        return {
            "action": action,
            "reason": "基于研究计划生成的自动化交易提案",
            "entry_price": current_price,
            "stop_loss": stop_loss if stop_loss else current_price * 0.95,
            "position_size": "10%",
        }
