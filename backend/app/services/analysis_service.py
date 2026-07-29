"""
技术分析服务
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional, cast

import pandas as pd
from app.config import settings
from app.core.ai.analysis_generator import ai_generator
from app.core.analysis.indicators import IndicatorCalculator, IndicatorResult
from app.models.ai_cache import AIAnalysisCache
from app.models.stock import Stock, StockDailyData, StockIndicator
from app.schemas.analysis import (
    AIAnalysisResponse,
    BOLLIndicator,
    FullReportResponse,
    IndicatorResponse,
    IndicatorsData,
    KDJIndicator,
    KeyLevels,
    MACDIndicator,
    MAIndicators,
    RSIIndicator,
    SignalData,
    TrendAnalysisResponse,
    TrendData,
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class AnalysisService:
    """技术分析服务类"""

    def __init__(self, db: AsyncSession):
        self.db = db

    @staticmethod
    def _to_float(value: Optional[Any]) -> Optional[float]:
        """将数据库数值安全转换为 float."""
        if value is None:
            return None
        try:
            return float(value)
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _to_decimal(value: Optional[Any]) -> Optional[Decimal]:
        """将数据库数值转换为 Decimal（运行时已是 Decimal，仅修正类型检查）."""
        return cast(Optional[Decimal], value)

    async def get_indicators(self, code: str) -> Optional[IndicatorResponse]:
        """
        获取股票技术指标
        """
        # 获取最新指标数据
        query = (
            select(StockIndicator)
            .where(StockIndicator.stock_code == code)
            .order_by(StockIndicator.trade_date.desc())
        )
        result = await self.db.execute(query)
        indicator = result.scalar_one_or_none()

        if not indicator:
            return None

        return IndicatorResponse(
            code=code,
            date=indicator.trade_date,
            indicators=IndicatorsData(
                MA=MAIndicators(
                    MA5=self._to_decimal(indicator.ma5),
                    MA10=self._to_decimal(indicator.ma10),
                    MA20=self._to_decimal(indicator.ma20),
                    MA60=self._to_decimal(indicator.ma60),
                )
                if any([indicator.ma5, indicator.ma10, indicator.ma20, indicator.ma60])
                else None,
                MACD=MACDIndicator(
                    DIF=self._to_decimal(indicator.macd_dif),
                    DEA=self._to_decimal(indicator.macd_dea),
                    MACD=self._to_decimal(indicator.macd_bar),
                    signal=indicator.macd_signal,
                    signal_text=self._get_signal_text(indicator.macd_signal),
                    signal_type=self._get_signal_type(indicator.macd_signal),
                )
                if indicator.macd_dif
                else None,
                KDJ=KDJIndicator(
                    K=self._to_decimal(indicator.kdj_k),
                    D=self._to_decimal(indicator.kdj_d),
                    J=self._to_decimal(indicator.kdj_j),
                    signal=indicator.kdj_signal,
                    signal_text=self._get_signal_text(indicator.kdj_signal),
                    signal_type=self._get_signal_type(indicator.kdj_signal),
                )
                if indicator.kdj_k
                else None,
                RSI=RSIIndicator(
                    RSI6=self._to_decimal(indicator.rsi6),
                    RSI12=self._to_decimal(indicator.rsi12),
                    RSI24=self._to_decimal(indicator.rsi24),
                    signal=indicator.rsi_signal,
                    signal_text=self._get_signal_text(indicator.rsi_signal),
                    signal_type=self._get_signal_type(indicator.rsi_signal),
                )
                if indicator.rsi6
                else None,
                BOLL=BOLLIndicator(
                    UP=self._to_decimal(indicator.boll_up),
                    MID=self._to_decimal(indicator.boll_mid),
                    LOW=self._to_decimal(indicator.boll_low),
                    position=indicator.boll_position,
                )
                if indicator.boll_up
                else None,
            ),
        )

    async def get_trend_analysis(self, code: str) -> Optional[TrendAnalysisResponse]:
        """
        获取趋势分析
        """
        # 获取历史K线数据
        query = (
            select(StockDailyData)
            .where(StockDailyData.stock_code == code)
            .order_by(StockDailyData.trade_date.desc())
            .limit(100)
        )
        result = await self.db.execute(query)
        daily_data = result.scalars().all()

        if len(daily_data) < 20:
            return TrendAnalysisResponse(
                code=code,
                trends=TrendData(
                    short_term="CONSOLIDATION",
                    medium_term="CONSOLIDATION",
                ),
                strength=50,
                support_levels=[],
                resistance_levels=[],
                signals=[],
            )

        # 转换为 DataFrame
        df = pd.DataFrame(
            [
                {
                    "date": d.trade_date,
                    "open": self._to_float(d.open_price),
                    "high": self._to_float(d.high_price),
                    "low": self._to_float(d.low_price),
                    "close": self._to_float(d.close_price),
                    "volume": d.volume,
                }
                for d in daily_data
            ]
        )
        df = df.sort_values("date")

        # 获取指标
        indicators = await self._get_indicator_result(code)

        # 计算趋势
        trend_data = IndicatorCalculator.calculate_trend(df, indicators)

        # 构建趋势对象
        trend_obj = TrendData(
            short_term=trend_data.get("short_term"),
            medium_term=trend_data.get("medium_term"),
            long_term=trend_data.get("long_term"),
        )

        # 生成信号
        signals = []
        if indicators.macd.signal in ["golden_cross", "death_cross"]:
            signals.append(
                SignalData(
                    type="buy" if indicators.macd.signal == "golden_cross" else "sell",
                    indicator="MACD",
                    description=f"MACD{indicators.macd.signal_text}",
                    confidence=0.8,
                )
            )

        return TrendAnalysisResponse(
            code=code,
            trends=trend_obj,
            strength=trend_data["strength"],
            support_levels=trend_data["support_levels"],
            resistance_levels=trend_data["resistance_levels"],
            signals=signals,
        )

    async def get_ai_analysis(
        self,
        code: str,
        force_refresh: bool = False,
    ) -> Optional[AIAnalysisResponse]:
        """
        获取AI分析说明
        """
        # 获取股票信息
        stock_query = select(Stock).where(Stock.code == code)
        result = await self.db.execute(stock_query)
        stock = result.scalar_one_or_none()

        if not stock:
            return None

        # 获取最新行情
        price_query = (
            select(StockDailyData)
            .where(StockDailyData.stock_code == code)
            .order_by(StockDailyData.trade_date.desc())
        )
        price_result = await self.db.execute(price_query)
        latest_data: Optional[StockDailyData] = price_result.scalar_one_or_none()

        if not latest_data:
            return AIAnalysisResponse(
                code=code,
                summary="暂无数据",
                suggestion="观望",
                risk_warning="数据不足，无法分析",
            )

        trade_date: date = latest_data.trade_date
        model_version = settings.INTERNAL_MODEL_NAME

        # 查询缓存
        if not force_refresh:
            cached = await self._get_cached_analysis(code, trade_date, model_version)
            if cached:
                key_levels = None
                if cached.key_levels:
                    key_levels = KeyLevels(
                        support=cached.key_levels.get("support"),
                        resistance=cached.key_levels.get("resistance"),
                    )
                return AIAnalysisResponse(
                    code=code,
                    summary=cached.summary or "",
                    suggestion=cached.suggestion or "观望",
                    risk_warning=cached.risk_warning or "",
                    key_levels=key_levels,
                    generated_at=datetime.utcnow(),
                    cached=True,
                )

        # 获取指标
        indicators = await self._get_indicator_result(code)

        # 获取趋势
        trend = await self.get_trend_analysis(code)
        trend_data: dict[str, Any] = trend.trends.model_dump() if trend else {}

        # 生成AI分析
        analysis = await ai_generator.generate_analysis(
            stock_code=code,
            stock_name=stock.name,
            current_price=self._to_float(latest_data.close_price) or 0,
            change_percent=self._to_float(latest_data.change_percent) or 0,
            indicators=indicators,
            trend_data=trend_data,
        )

        # 写入缓存
        await self._save_analysis_cache(
            code=code,
            trade_date=trade_date,
            model_version=model_version,
            analysis=analysis,
        )

        key_levels = None
        raw_key_levels = analysis.get("key_levels")
        if isinstance(raw_key_levels, dict):
            key_levels = KeyLevels(
                support=raw_key_levels.get("support"),
                resistance=raw_key_levels.get("resistance"),
            )

        return AIAnalysisResponse(
            code=code,
            summary=analysis.get("summary", ""),
            suggestion=analysis.get("suggestion", ""),
            risk_warning=analysis.get("risk_warning", ""),
            key_levels=key_levels,
            generated_at=datetime.utcnow(),
            cached=False,
        )

    async def _get_cached_analysis(
        self,
        code: str,
        trade_date: date,
        model_version: str,
    ) -> Optional[AIAnalysisCache]:
        """查询AI分析缓存."""
        query = (
            select(AIAnalysisCache)
            .where(AIAnalysisCache.stock_code == code)
            .where(AIAnalysisCache.trade_date == trade_date)
            .where(AIAnalysisCache.model_version == model_version)
            .order_by(AIAnalysisCache.id.desc())
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def _save_analysis_cache(
        self,
        code: str,
        trade_date: date,
        model_version: str,
        analysis: dict[str, Any],
    ) -> None:
        """保存AI分析缓存."""
        cache = AIAnalysisCache(
            stock_code=code,
            trade_date=trade_date,
            summary=analysis.get("summary"),
            suggestion=analysis.get("suggestion"),
            risk_warning=analysis.get("risk_warning"),
            key_levels=analysis.get("key_levels"),
            model_version=model_version,
        )
        self.db.add(cache)
        await self.db.commit()

    async def get_full_report(self, code: str) -> Optional[FullReportResponse]:
        """
        获取综合分析报告
        """
        # 获取股票信息
        stock_query = select(Stock).where(Stock.code == code)
        result = await self.db.execute(stock_query)
        stock = result.scalar_one_or_none()

        if not stock:
            return None

        # 获取最新行情
        price_query = (
            select(StockDailyData)
            .where(StockDailyData.stock_code == code)
            .order_by(StockDailyData.trade_date.desc())
        )
        price_result = await self.db.execute(price_query)
        latest_data: Optional[StockDailyData] = price_result.scalar_one_or_none()

        # 获取技术指标
        indicators = await self.get_indicators(code)

        # 获取趋势分析
        trend = await self.get_trend_analysis(code)

        # 获取AI分析
        ai_analysis = await self.get_ai_analysis(code)

        return FullReportResponse(
            code=code,
            name=stock.name,
            date=latest_data.trade_date if latest_data else None,
            price=self._to_decimal(latest_data.close_price) if latest_data else None,
            change_percent=self._to_decimal(latest_data.change_percent) if latest_data else None,
            indicators=indicators.indicators if indicators else None,
            trend=trend.trends if trend else None,
            strength=trend.strength if trend else None,
            ai_analysis=ai_analysis,
        )

    async def _get_indicator_result(self, code: str) -> IndicatorResult:
        """获取指标结果对象"""
        # 从数据库获取指标
        query = (
            select(StockIndicator)
            .where(StockIndicator.stock_code == code)
            .order_by(StockIndicator.trade_date.desc())
        )
        result = await self.db.execute(query)
        indicator = result.scalar_one_or_none()

        if not indicator:
            # 返回空指标
            from app.core.analysis.indicators import BOLLData, KDJData, MACDData, MAData, RSIData

            return IndicatorResult(
                ma=MAData(),
                macd=MACDData(),
                kdj=KDJData(),
                rsi=RSIData(),
                boll=BOLLData(),
            )

        # 构建指标结果
        from app.core.analysis.indicators import BOLLData, KDJData, MACDData, MAData, RSIData

        return IndicatorResult(
            ma=MAData(
                ma5=self._to_float(indicator.ma5),
                ma10=self._to_float(indicator.ma10),
                ma20=self._to_float(indicator.ma20),
                ma60=self._to_float(indicator.ma60),
            ),
            macd=MACDData(
                dif=self._to_float(indicator.macd_dif),
                dea=self._to_float(indicator.macd_dea),
                bar=self._to_float(indicator.macd_bar),
                signal=indicator.macd_signal or "neutral",
            ),
            kdj=KDJData(
                k=self._to_float(indicator.kdj_k),
                d=self._to_float(indicator.kdj_d),
                j=self._to_float(indicator.kdj_j),
                signal=indicator.kdj_signal or "neutral",
            ),
            rsi=RSIData(
                rsi6=self._to_float(indicator.rsi6),
                rsi12=self._to_float(indicator.rsi12),
                rsi24=self._to_float(indicator.rsi24),
                signal=indicator.rsi_signal or "neutral",
            ),
            boll=BOLLData(
                up=self._to_float(indicator.boll_up),
                mid=self._to_float(indicator.boll_mid),
                low=self._to_float(indicator.boll_low),
                position=indicator.boll_position or "middle",
            ),
        )

    @staticmethod
    def _get_signal_text(signal: Optional[str]) -> str:
        """获取信号文本"""
        signal_map = {
            "golden_cross": "金叉",
            "death_cross": "死叉",
            "overbought": "超买",
            "oversold": "超卖",
            "above": "上方",
            "below": "下方",
            "neutral": "中性",
            "strong": "强势",
            "weak": "弱势",
        }
        if signal is None:
            return "中性"
        return signal_map.get(signal, "中性")

    @staticmethod
    def _get_signal_type(signal: Optional[str]) -> str:
        """获取信号类型"""
        if signal in ["golden_cross", "oversold", "above", "strong"]:
            return "buy"
        elif signal in ["death_cross", "overbought", "below", "weak"]:
            return "sell"
        return "neutral"
