"""牛市研究员."""
from typing import Any

from app.core.ai.agents.base import BaseAgent
from app.core.ai.prompts import DISCLAIMER


class BullResearcher(BaseAgent):
    """牛市研究员，提炼看涨逻辑."""

    async def analyze(
        self,
        stock_code: str,
        stock_name: str,
        technical_report: dict[str, Any],
        fundamental_report: dict[str, Any],
        sentiment_report: dict[str, Any],
        news_report: dict[str, Any],
    ) -> str:
        """生成看涨案例."""
        prompt = self._build_prompt(
            stock_code,
            stock_name,
            technical_report,
            fundamental_report,
            sentiment_report,
            news_report,
        )

        response = await self._call_llm(prompt)
        if response:
            return response.strip()[:500]

        return self._fallback_analysis(technical_report, fundamental_report)

    def _build_prompt(
        self,
        stock_code: str,
        stock_name: str,
        technical_report: dict[str, Any],
        fundamental_report: dict[str, Any],
        sentiment_report: dict[str, Any],
        news_report: dict[str, Any],
    ) -> str:
        """构建提示词."""
        return f"""你是一位看涨分析师，请从以下报告中提炼最强看涨逻辑。

【股票】{stock_code} {stock_name}

【技术面】{technical_report}

【基本面】{fundamental_report}

【情绪面】{sentiment_report}

【新闻事件】{news_report}

请用200字以内列出最强的3-5条看涨理由，只输出看多观点。

{DISCLAIMER}"""

    def _fallback_analysis(
        self,
        technical_report: dict[str, Any],
        fundamental_report: dict[str, Any],
    ) -> str:
        """降级分析."""
        signals = technical_report.get("signals", [])
        score = fundamental_report.get("score", 50)
        reasons = []
        if signals:
            reasons.append(f"技术面信号：{', '.join(signals[:3])}")
        if score > 60:
            reasons.append("基本面评分较高")
        return "；".join(reasons) if reasons else "暂无明确看涨理由"
