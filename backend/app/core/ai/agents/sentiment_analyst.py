"""情绪分析师."""

import json
from typing import Any, List

from app.core.ai.agents.base import BaseAgent
from app.core.ai.prompts import DISCLAIMER


class SentimentAnalyst(BaseAgent):
    """情绪分析师."""

    async def analyze(
        self,
        stock_code: str,
        stock_name: str,
        news: List[dict[str, Any]],
    ) -> dict[str, Any]:
        """生成情绪分析报告."""
        prompt = self._build_prompt(stock_code, stock_name, news)

        response = await self._call_llm(prompt)
        if response:
            json_str = self._extract_json(response)
            if json_str:
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    pass

        return self._fallback_analysis(news)

    def _build_prompt(
        self,
        stock_code: str,
        stock_name: str,
        news: List[dict[str, Any]],
    ) -> str:
        """构建提示词."""
        news_text = "\n".join([f"- {n.get('title', '')}" for n in news[:10]])

        return f"""请根据以下新闻分析市场情绪，以JSON格式输出。

【股票信息】
股票代码：{stock_code}
股票名称：{stock_name}

【相关新闻】
{news_text if news_text else '无相关新闻'}

请输出以下JSON字段：
- sentiment_band: 情绪带（乐观/中性/悲观）
- score: 情绪分数（-100到100，越高考好）
- confidence: 置信度（0-100）
- narrative: 情绪叙述（100字以内）

{DISCLAIMER}"""

    def _fallback_analysis(self, news: List[dict[str, Any]]) -> dict[str, Any]:
        """降级分析."""
        return {
            "sentiment_band": "中性",
            "score": 0,
            "confidence": 50,
            "narrative": f"共 {len(news)} 条新闻，未能完成情绪分析",
        }
