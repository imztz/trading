"""保守风险分析师."""
from typing import Any

from app.core.ai.agents.base import BaseAgent
from app.core.ai.prompts import DISCLAIMER


class ConservativeAnalyst(BaseAgent):
    """保守风险分析师，强调资本保护."""

    async def analyze(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        research_plan: dict[str, Any],
        technical_report: dict[str, Any],
        fundamental_report: dict[str, Any],
    ) -> str:
        """生成保守视角风险评估."""
        prompt = self._build_prompt(
            stock_code,
            stock_name,
            current_price,
            research_plan,
            technical_report,
            fundamental_report,
        )

        response = await self._call_llm(prompt)
        if response:
            return response.strip()[:400]

        return "保守视角：建议控制仓位，设置止损，避免追高。"

    def _build_prompt(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        research_plan: dict[str, Any],
        technical_report: dict[str, Any],
        fundamental_report: dict[str, Any],
    ) -> str:
        """构建提示词."""
        return f"""你是一位保守风险分析师，请从资本保护角度评估以下投资计划。

【股票】{stock_code} {stock_name}
当前价格：{current_price:.2f}

【投资计划】{research_plan}

【技术面】{technical_report}

【基本面风险】{fundamental_report.get('risk_flags', [])}

请用150字以内说明：主要下行风险、建议止损位、建议仓位上限。

{DISCLAIMER}"""
