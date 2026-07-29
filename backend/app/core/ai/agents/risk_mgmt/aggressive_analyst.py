"""激进风险分析师."""
from typing import Any

from app.core.ai.agents.base import BaseAgent
from app.core.ai.prompts import DISCLAIMER


class AggressiveAnalyst(BaseAgent):
    """激进风险分析师，关注上行空间."""

    async def analyze(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        research_plan: dict[str, Any],
        technical_report: dict[str, Any],
    ) -> str:
        """生成激进视角风险评估."""
        prompt = self._build_prompt(
            stock_code,
            stock_name,
            current_price,
            research_plan,
            technical_report,
        )

        response = await self._call_llm(prompt)
        if response:
            return response.strip()[:400]

        return "激进视角：关注突破后上行空间，可接受较高波动。"

    def _build_prompt(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        research_plan: dict[str, Any],
        technical_report: dict[str, Any],
    ) -> str:
        """构建提示词."""
        return f"""你是一位激进风险分析师，请从追求高收益的角度评估以下投资计划。

【股票】{stock_code} {stock_name}
当前价格：{current_price:.2f}

【投资计划】{research_plan}

【技术面】{technical_report}

请用150字以内说明：潜在上行空间、适合加仓的场景、可承受的最大回撤。

{DISCLAIMER}"""
