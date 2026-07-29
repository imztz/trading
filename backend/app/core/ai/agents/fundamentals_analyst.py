"""基本面分析师."""
import json
from typing import Any

from app.core.ai.agents.base import BaseAgent
from app.core.ai.prompts import DISCLAIMER


class FundamentalsAnalyst(BaseAgent):
    """基本面分析师."""

    async def analyze(
        self, stock_code: str, stock_name: str, fundamentals: dict[str, Any]
    ) -> dict[str, Any]:
        """生成基本面分析报告."""
        prompt = self._build_prompt(stock_code, stock_name, fundamentals)

        response = await self._call_llm(prompt)
        if response:
            json_str = self._extract_json(response)
            if json_str:
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    pass

        return self._fallback_analysis(fundamentals)

    def _build_prompt(self, stock_code: str, stock_name: str, fundamentals: dict[str, Any]) -> str:
        """构建提示词."""
        return f"""请根据以下基本面数据生成分析，以JSON格式输出。

【股票信息】
股票代码：{stock_code}
股票名称：{stock_name}

【基本面数据】
市盈率TTM：{fundamentals.get('pe_ttm', '无')}
市净率：{fundamentals.get('pb', '无')}
ROE：{fundamentals.get('roe', '无')}%
毛利率：{fundamentals.get('gross_margin', '无')}%
净利率：{fundamentals.get('net_margin', '无')}%
营收增长率：{fundamentals.get('revenue_growth', '无')}%
净利润增长率：{fundamentals.get('profit_growth', '无')}%
资产负债率：{fundamentals.get('debt_ratio', '无')}%

请输出以下JSON字段：
- summary: 基本面综述（100字以内）
- valuation: 估值判断（50字以内）
- profitability: 盈利能力判断（50字以内）
- risk_flags: 风险点列表（字符串数组）
- score: 基本面评分（0-100整数）

{DISCLAIMER}"""

    def _fallback_analysis(self, fundamentals: dict[str, Any]) -> dict[str, Any]:
        """降级分析."""
        pe = fundamentals.get("pe_ttm")
        pb = fundamentals.get("pb")
        roe = fundamentals.get("roe")

        risk_flags = []
        score = 50

        if pe is not None and pe < 0:
            risk_flags.append("市盈率为负，公司可能亏损")
            score -= 15
        elif pe is not None and pe > 50:
            risk_flags.append("市盈率较高")
            score -= 5

        if roe is not None and roe > 15:
            score += 10
        elif roe is not None and roe < 5:
            risk_flags.append("ROE较低")
            score -= 10

        return {
            "summary": "基于现有基本面数据的自动化分析",
            "valuation": f"PE: {pe}, PB: {pb}" if pe or pb else "估值数据不足",
            "profitability": f"ROE: {roe}" if roe else "盈利能力数据不足",
            "risk_flags": risk_flags,
            "score": max(0, min(100, score)),
        }
