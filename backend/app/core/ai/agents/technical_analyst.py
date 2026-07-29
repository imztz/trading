"""技术面分析师."""

from typing import Any

from app.core.ai.agents.base import BaseAgent
from app.core.ai.prompts import DISCLAIMER
from app.core.ai.schemas import KeyLevels, TechnicalAnalysisReport
from app.core.analysis.indicators import IndicatorResult


class TechnicalAnalyst(BaseAgent):
    """技术面分析师."""

    async def analyze(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        change_percent: float,
        indicators: IndicatorResult,
        trend_data: dict[str, Any],
    ) -> TechnicalAnalysisReport:
        """生成技术面分析报告."""
        prompt = self._build_prompt(
            stock_code, stock_name, current_price, change_percent, indicators, trend_data
        )

        result = await self._generate_structured(prompt, TechnicalAnalysisReport)
        if result:
            return result

        return self._fallback_analysis(indicators, trend_data)

    def _build_prompt(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        change_percent: float,
        indicators: IndicatorResult,
        trend_data: dict[str, Any],
    ) -> str:
        """构建提示词."""
        macd = f"MACD: {indicators.macd.signal_text}"
        if indicators.macd.dif is not None and indicators.macd.dea is not None:
            macd += f" (DIF={indicators.macd.dif:.2f}, DEA={indicators.macd.dea:.2f})"

        kdj = f"KDJ: {indicators.kdj.signal_text}"
        if indicators.kdj.k is not None and indicators.kdj.d is not None:
            kdj += f" (K={indicators.kdj.k:.1f}, D={indicators.kdj.d:.1f})"

        rsi = f"RSI: {indicators.rsi.signal_text}"
        if indicators.rsi.rsi6 is not None:
            rsi += f" ({indicators.rsi.rsi6:.1f})"

        ma = "均线: "
        if indicators.ma.ma5 is not None and indicators.ma.ma10 is not None:
            ma += "多头排列" if indicators.ma.ma5 > indicators.ma.ma10 else "空头排列"

        return f"""请根据以下股票数据生成技术面分析，以JSON格式输出。

【股票信息】
股票代码：{stock_code}
股票名称：{stock_name}
当前价格：{current_price:.2f}
涨跌幅：{change_percent:+.2f}%

【技术指标】
{macd}
{kdj}
{rsi}
{ma}
布林带：位于{indicators.boll.position}轨

【趋势判断】
短期趋势：{trend_data.get('short_term', '震荡')}
中期趋势：{trend_data.get('medium_term', '震荡')}
趋势强度：{trend_data.get('strength', 50)}/100
支撑位：{trend_data.get('support_levels', [])}
压力位：{trend_data.get('resistance_levels', [])}

请输出以下JSON字段：
- summary: 技术面综述（100字以内）
- trend: 趋势判断（50字以内）
- signals: 关键信号列表（3-5条字符串）
- key_levels: {{"support": 支撑位数值, "resistance": 压力位数值}}

{DISCLAIMER}"""

    def _fallback_analysis(
        self,
        indicators: IndicatorResult,
        trend_data: dict[str, Any],
    ) -> TechnicalAnalysisReport:
        """降级分析."""
        signals = []
        if indicators.macd.signal == "golden_cross":
            signals.append("MACD金叉")
        elif indicators.macd.signal == "death_cross":
            signals.append("MACD死叉")

        if indicators.kdj.signal == "overbought":
            signals.append("KDJ超买")
        elif indicators.kdj.signal == "oversold":
            signals.append("KDJ超卖")

        short_term = trend_data.get("short_term", "CONSOLIDATION")
        if short_term == "UP":
            signals.append("短期趋势向上")
        elif short_term == "DOWN":
            signals.append("短期趋势向下")

        support_levels = trend_data.get("support_levels", [])
        resistance_levels = trend_data.get("resistance_levels", [])

        return TechnicalAnalysisReport(
            summary="基于现有技术指标的自动化分析",
            trend=trend_data.get("short_term", "震荡"),
            signals=signals,
            key_levels=KeyLevels(
                support=min(support_levels) if support_levels else None,
                resistance=max(resistance_levels) if resistance_levels else None,
            ),
        )
