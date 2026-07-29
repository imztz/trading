"""新闻/事件分析师."""

import json
from typing import Any, List

from app.core.ai.agents.base import BaseAgent
from app.core.ai.prompts import DISCLAIMER


class NewsAnalyst(BaseAgent):
    """新闻/事件分析师."""

    async def analyze(
        self,
        stock_code: str,
        stock_name: str,
        news: List[dict[str, Any]],
    ) -> dict[str, Any]:
        """生成新闻事件影响分析."""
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

        return f"""请根据以下新闻分析事件影响，以JSON格式输出。

【股票信息】
股票代码：{stock_code}
股票名称：{stock_name}

【新闻列表】
{news_text if news_text else '无相关新闻'}

请输出以下JSON字段：
- key_events: 关键事件列表（字符串数组）
- impact_level: 影响级别（高/中/低）
- impact_direction: 影响方向（正面/负面/中性）
- summary: 事件影响综述（100字以内）

{DISCLAIMER}"""

    def _fallback_analysis(self, news: List[dict[str, Any]]) -> dict[str, Any]:
        """降级分析."""
        return {
            "key_events": [n.get("title", "") for n in news[:3]],
            "impact_level": "低",
            "impact_direction": "中性",
            "summary": f"共 {len(news)} 条新闻，未能完成深度事件分析",
        }
