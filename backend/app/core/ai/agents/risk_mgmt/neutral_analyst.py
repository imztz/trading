"""中性风险分析师."""
from typing import Any

from app.core.ai.agents.base import BaseAgent
from app.core.ai.prompts import DISCLAIMER
from app.core.ai.schemas import RiskAssessment


class NeutralAnalyst(BaseAgent):
    """中性风险分析师，平衡激进与保守观点."""

    async def analyze(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        aggressive_view: str,
        conservative_view: str,
        technical_report: dict[str, Any],
    ) -> RiskAssessment:
        """生成风险调整后的评估."""
        prompt = self._build_prompt(
            stock_code,
            stock_name,
            current_price,
            aggressive_view,
            conservative_view,
            technical_report,
        )

        result = await self._generate_structured(prompt, RiskAssessment)
        if result:
            return result

        return self._fallback_assessment(technical_report)

    def _build_prompt(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        aggressive_view: str,
        conservative_view: str,
        technical_report: dict[str, Any],
    ) -> str:
        """构建提示词."""
        tech_levels = technical_report.get("key_levels", {})
        return f"""你是中性风险分析师，请综合激进和保守观点，给出平衡的风险评估，以JSON格式输出。

【股票】{stock_code} {stock_name}
当前价格：{current_price:.2f}

【激进观点】{aggressive_view}

【保守观点】{conservative_view}

【技术面关键价位】{tech_levels}

请输出以下JSON字段：
- risk_level: 风险等级（低/中/高）
- risk_points: 主要风险点列表（字符串数组）
- stop_loss_suggestion: 建议止损位（数值）
- position_suggestion: 仓位建议（如轻仓观望、半仓参与、重仓参与）

{DISCLAIMER}"""

    def _fallback_assessment(self, technical_report: dict[str, Any]) -> RiskAssessment:
        """降级评估."""
        tech_levels = technical_report.get("key_levels", {})
        support = tech_levels.get("support")
        return RiskAssessment(
            risk_level="中",
            risk_points=["模型不可用，基于历史数据评估"],
            stop_loss_suggestion=support * 0.95 if support else None,
            position_suggestion="轻仓观望",
        )
