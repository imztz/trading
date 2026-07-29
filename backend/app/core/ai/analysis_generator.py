"""AI分析生成器."""

import json
import logging
import re
from typing import Any

import httpx
from app.config import settings
from app.core.ai.prompts import SYSTEM_PROMPT, TECHNICAL_ANALYSIS_PROMPT
from app.core.ai.schemas import AIAnalysisResult, KeyLevels
from app.core.analysis.indicators import IndicatorResult

logger = logging.getLogger(__name__)


class AIAnalysisGenerator:
    """AI分析生成器."""

    def __init__(self) -> None:
        self.model_url = settings.INTERNAL_MODEL_URL
        self.model_key = settings.INTERNAL_MODEL_KEY
        self.model_name = settings.INTERNAL_MODEL_NAME
        self.temperature = settings.AI_TEMPERATURE

    async def generate_analysis(
        self,
        stock_code: str,
        stock_name: str,
        current_price: float,
        change_percent: float,
        indicators: IndicatorResult,
        trend_data: dict[str, Any],
    ) -> dict[str, Any]:
        """生成AI分析.

        Returns:
            {
                "summary": "技术面综述",
                "suggestion": "操作建议",
                "risk_warning": "风险提示",
                "key_levels": {"support": xx, "resistance": xx},
            }
        """
        if not self.model_url:
            logger.warning("未配置内部模型URL，使用模板生成分析")
            return self._generate_template_analysis(
                stock_code, stock_name, indicators, trend_data
            ).to_dict()

        try:
            prompt = self._build_prompt(
                stock_code, stock_name, current_price, change_percent, indicators, trend_data
            )
            response = await self._call_model(prompt)

            if response:
                result = self._parse_response(response)
                return result.to_dict()
            return self._generate_template_analysis(
                stock_code, stock_name, indicators, trend_data
            ).to_dict()

        except Exception as e:
            logger.error(f"AI分析生成失败: {e}")
            return self._generate_template_analysis(
                stock_code, stock_name, indicators, trend_data
            ).to_dict()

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
        macd_desc = f"MACD: {indicators.macd.signal_text}"
        if indicators.macd.dif is not None and indicators.macd.dea is not None:
            macd_desc += f" (DIF={indicators.macd.dif:.2f}, DEA={indicators.macd.dea:.2f})"

        kdj_desc = f"KDJ: {indicators.kdj.signal_text}"
        if indicators.kdj.k is not None and indicators.kdj.d is not None:
            kdj_desc += f" (K={indicators.kdj.k:.1f}, D={indicators.kdj.d:.1f})"

        rsi_desc = f"RSI: {indicators.rsi.signal_text}"
        if indicators.rsi.rsi6 is not None:
            rsi_desc += f" ({indicators.rsi.rsi6:.1f})"

        ma_desc = "均线: "
        if indicators.ma.ma5 is not None and indicators.ma.ma10 is not None:
            if indicators.ma.ma5 > indicators.ma.ma10:
                ma_desc += "MA5上穿MA10（多头排列）"
            else:
                ma_desc += "MA5下穿MA10（空头排列）"

        boll_desc = f"布林带: 位于{indicators.boll.position}轨"

        indicator_description = "\n".join(
            [
                macd_desc,
                kdj_desc,
                rsi_desc,
                ma_desc,
                boll_desc,
            ]
        )

        support_levels = trend_data.get("support_levels", [])
        resistance_levels = trend_data.get("resistance_levels", [])

        return TECHNICAL_ANALYSIS_PROMPT.format(
            stock_code=stock_code,
            stock_name=stock_name,
            current_price=current_price,
            change_percent=change_percent,
            indicator_description=indicator_description,
            short_term=trend_data.get("short_term", "震荡"),
            medium_term=trend_data.get("medium_term", "震荡"),
            strength=trend_data.get("strength", 50),
            support_levels=support_levels if support_levels else "无",
            resistance_levels=resistance_levels if resistance_levels else "无",
            disclaimer="",
        )

    async def _call_model(self, prompt: str) -> str:
        """调用内部模型."""
        headers = {
            "Content-Type": "application/json",
        }
        if self.model_key:
            headers["Authorization"] = f"Bearer {self.model_key}"

        payload = {
            "model": self.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "temperature": self.temperature,
            "max_tokens": 500,
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.model_url}/v1/chat/completions", headers=headers, json=payload
            )
            response.raise_for_status()
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            return content

    def _parse_response(self, response: str) -> AIAnalysisResult:
        """解析模型响应为结构化结果."""
        cleaned = self._extract_json(response)
        if cleaned:
            try:
                data = json.loads(cleaned)
                return self._normalize_result(data)
            except json.JSONDecodeError:
                logger.warning("模型输出不是有效JSON，使用关键词解析")

        return self._keyword_parse(response)

    def _extract_json(self, response: str) -> str:
        """从模型响应中提取JSON."""
        response = response.strip()
        if response.startswith("{") and response.endswith("}"):
            return response

        code_block = re.search(r"```(?:json)?\s*(.*?)\s*```", response, re.DOTALL)
        if code_block:
            return code_block.group(1)

        json_match = re.search(r"(\{.*\})", response, re.DOTALL)
        if json_match:
            return json_match.group(1)

        return ""

    def _normalize_result(self, data: dict[str, Any]) -> AIAnalysisResult:
        """将字典归一化为AIAnalysisResult."""
        key_levels = data.get("key_levels", {})
        if isinstance(key_levels, dict):
            key_levels_obj = KeyLevels(
                support=key_levels.get("support"),
                resistance=key_levels.get("resistance"),
            )
        else:
            key_levels_obj = KeyLevels()

        return AIAnalysisResult(
            summary=str(data.get("summary", data.get("技术面综述", "")))[:200],
            suggestion=str(data.get("suggestion", data.get("操作建议", "观望")))[:100],
            risk_warning=str(data.get("risk_warning", data.get("风险提示", "")))[:200],
            key_levels=key_levels_obj,
        )

    def _keyword_parse(self, response: str) -> AIAnalysisResult:
        """关键词解析回退."""
        result = AIAnalysisResult()
        lines = response.strip().split("\n")

        for line in lines:
            line = line.strip()
            if not line:
                continue
            if "综述" in line or "技术面" in line:
                result.summary = self._extract_content(line)[:200]
            elif "建议" in line or "操作" in line:
                result.suggestion = self._extract_content(line)[:100]
            elif "风险" in line or "提示" in line:
                result.risk_warning = self._extract_content(line)[:200]
            elif "支撑位" in line or "压力位" in line:
                result.key_levels = self._extract_key_levels(line)

        return result

    def _extract_content(self, line: str) -> str:
        """提取内容（去除标签）."""
        prefixes = [
            "1.",
            "2.",
            "3.",
            "4.",
            "5.",
            "6.",
            "7.",
            "技术面综述：",
            "操作建议：",
            "风险提示：",
            "关键价位：",
            "综合综述：",
            "综合评级：",
            "仓位建议：",
            "止损建议：",
            "-",
            "*",
        ]
        for prefix in prefixes:
            if line.startswith(prefix):
                line = line[len(prefix) :].strip()
        return line

    def _extract_key_levels(self, line: str) -> KeyLevels:
        """提取关键价位."""
        support_match = re.search(r"支撑位[:：]?\s*(\d+\.?\d*)", line)
        resistance_match = re.search(r"压力位[:：]?\s*(\d+\.?\d*)", line)
        return KeyLevels(
            support=float(support_match.group(1)) if support_match else None,
            resistance=float(resistance_match.group(1)) if resistance_match else None,
        )

    def _generate_template_analysis(
        self,
        stock_code: str,
        stock_name: str,
        indicators: IndicatorResult,
        trend_data: dict[str, Any],
    ) -> AIAnalysisResult:
        """使用模板生成分析（降级方案）."""
        summary_parts = []

        if indicators.macd.signal == "golden_cross":
            summary_parts.append("MACD金叉形成")
        elif indicators.macd.signal == "death_cross":
            summary_parts.append("MACD死叉形成")

        if indicators.kdj.signal == "overbought":
            summary_parts.append("KDJ超买")
        elif indicators.kdj.signal == "oversold":
            summary_parts.append("KDJ超卖")

        if trend_data.get("short_term") == "UP":
            summary_parts.append("短期趋势向上")
        elif trend_data.get("short_term") == "DOWN":
            summary_parts.append("短期趋势向下")

        summary = "，".join(summary_parts) if summary_parts else "技术面中性"

        buy_signals = sum(
            [
                indicators.macd.signal_type == "buy",
                indicators.kdj.signal_type == "buy",
                indicators.rsi.signal_type == "buy",
                trend_data.get("short_term") == "UP",
            ]
        )
        sell_signals = sum(
            [
                indicators.macd.signal_type == "sell",
                indicators.kdj.signal_type == "sell",
                indicators.rsi.signal_type == "sell",
                trend_data.get("short_term") == "DOWN",
            ]
        )

        if buy_signals >= 3:
            suggestion = "买入"
        elif buy_signals >= 2:
            suggestion = "关注"
        elif sell_signals >= 3:
            suggestion = "卖出"
        elif sell_signals >= 2:
            suggestion = "观望"
        else:
            suggestion = "观望"

        strength = trend_data.get("strength", 50)
        if strength > 80:
            risk = "趋势较强，注意回调风险"
        elif strength < 30:
            risk = "趋势较弱，注意下跌风险"
        elif indicators.kdj.signal == "overbought":
            risk = "技术指标超买，注意回调"
        elif indicators.kdj.signal == "oversold":
            risk = "技术指标超卖，可能反弹"
        else:
            risk = "注意控制仓位"

        key_levels = KeyLevels()
        support_levels = trend_data.get("support_levels", [])
        resistance_levels = trend_data.get("resistance_levels", [])
        if support_levels:
            key_levels.support = min(support_levels)
        if resistance_levels:
            key_levels.resistance = max(resistance_levels)

        return AIAnalysisResult(
            summary=summary,
            suggestion=suggestion,
            risk_warning=risk,
            key_levels=key_levels,
        )


ai_generator = AIAnalysisGenerator()
