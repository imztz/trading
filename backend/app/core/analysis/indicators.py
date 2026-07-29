"""
技术指标计算模块
使用 TA-Lib 计算各种技术指标
"""

import logging
from dataclasses import dataclass
from typing import Any, Dict, Optional

import numpy as np
import pandas as pd
import talib
from numpy.typing import NDArray

logger = logging.getLogger(__name__)


@dataclass
class MAData:
    """移动平均线数据"""

    ma5: Optional[float] = None
    ma10: Optional[float] = None
    ma20: Optional[float] = None
    ma60: Optional[float] = None


@dataclass
class MACDData:
    """MACD数据"""

    dif: Optional[float] = None
    dea: Optional[float] = None
    bar: Optional[float] = None
    signal: str = "neutral"
    signal_text: str = "中性"
    signal_type: str = "neutral"


@dataclass
class KDJData:
    """KDJ数据"""

    k: Optional[float] = None
    d: Optional[float] = None
    j: Optional[float] = None
    signal: str = "neutral"
    signal_text: str = "中性"
    signal_type: str = "neutral"


@dataclass
class RSIData:
    """RSI数据"""

    rsi6: Optional[float] = None
    rsi12: Optional[float] = None
    rsi24: Optional[float] = None
    signal: str = "neutral"
    signal_text: str = "中性"
    signal_type: str = "neutral"


@dataclass
class BOLLData:
    """布林带数据"""

    up: Optional[float] = None
    mid: Optional[float] = None
    low: Optional[float] = None
    position: str = "middle"


@dataclass
class IndicatorResult:
    """指标计算结果"""

    ma: MAData
    macd: MACDData
    kdj: KDJData
    rsi: RSIData
    boll: BOLLData


class IndicatorCalculator:
    """技术指标计算器"""

    @staticmethod
    def calculate_all(df: pd.DataFrame) -> Optional[IndicatorResult]:
        """
        计算所有技术指标

        Args:
            df: DataFrame with columns: open, high, low, close, volume

        Returns:
            IndicatorResult or None
        """
        if df.empty or len(df) < 60:
            logger.warning(f"数据不足，需要至少60条，当前{len(df)}条")
            return None

        try:
            close = df["close"].values
            high = df["high"].values
            low = df["low"].values

            # 计算各项指标
            ma = IndicatorCalculator._calculate_ma(close)
            macd = IndicatorCalculator._calculate_macd(close)
            kdj = IndicatorCalculator._calculate_kdj(high, low, close)
            rsi = IndicatorCalculator._calculate_rsi(close)
            boll = IndicatorCalculator._calculate_boll(close)

            return IndicatorResult(
                ma=ma,
                macd=macd,
                kdj=kdj,
                rsi=rsi,
                boll=boll,
            )
        except Exception as e:
            logger.error(f"指标计算失败: {e}")
            return None

    @staticmethod
    def _calculate_ma(close: NDArray[np.float64]) -> MAData:
        """计算移动平均线"""
        ma5 = talib.MA(close, timeperiod=5)[-1] if len(close) >= 5 else None
        ma10 = talib.MA(close, timeperiod=10)[-1] if len(close) >= 10 else None
        ma20 = talib.MA(close, timeperiod=20)[-1] if len(close) >= 20 else None
        ma60 = talib.MA(close, timeperiod=60)[-1] if len(close) >= 60 else None

        return MAData(
            ma5=round(ma5, 2) if ma5 is not None and not np.isnan(ma5) else None,
            ma10=round(ma10, 2) if ma10 is not None and not np.isnan(ma10) else None,
            ma20=round(ma20, 2) if ma20 is not None and not np.isnan(ma20) else None,
            ma60=round(ma60, 2) if ma60 is not None and not np.isnan(ma60) else None,
        )

    @staticmethod
    def _calculate_macd(close: NDArray[np.float64]) -> MACDData:
        """计算MACD"""
        if len(close) < 26:
            return MACDData()

        dif, dea, bar = talib.MACD(close, fastperiod=12, slowperiod=26, signalperiod=9)

        dif_val = dif[-1] if dif[-1] is not None and not np.isnan(dif[-1]) else None
        dea_val = dea[-1] if dea[-1] is not None and not np.isnan(dea[-1]) else None
        bar_val = bar[-1] if bar[-1] is not None and not np.isnan(bar[-1]) else None

        # 判断信号
        signal = "neutral"
        signal_text = "中性"
        signal_type = "neutral"

        if dif_val is not None and dea_val is not None:
            # 金叉：DIF上穿DEA
            if dif[-1] > dea[-1] and dif[-2] <= dea[-2]:
                signal = "golden_cross"
                signal_text = "金叉"
                signal_type = "buy"
            # 死叉：DIF下穿DEA
            elif dif[-1] < dea[-1] and dif[-2] >= dea[-2]:
                signal = "death_cross"
                signal_text = "死叉"
                signal_type = "sell"
            elif dif[-1] > dea[-1]:
                signal = "above"
                signal_text = "DIF>DEA"
                signal_type = "buy"
            else:
                signal = "below"
                signal_text = "DIF<DEA"
                signal_type = "sell"

        return MACDData(
            dif=round(dif_val, 4) if dif_val else None,
            dea=round(dea_val, 4) if dea_val else None,
            bar=round(bar_val, 4) if bar_val else None,
            signal=signal,
            signal_text=signal_text,
            signal_type=signal_type,
        )

    @staticmethod
    def _calculate_kdj(
        high: NDArray[np.float64], low: NDArray[np.float64], close: NDArray[np.float64]
    ) -> KDJData:
        """计算KDJ"""
        if len(close) < 9:
            return KDJData()

        # 计算 RSV
        lowest_low = talib.MIN(low, timeperiod=9)
        highest_high = talib.MAX(high, timeperiod=9)
        rsv = (close - lowest_low) / (highest_high - lowest_low) * 100

        # 计算 K, D, J
        k = talib.EMA(rsv, timeperiod=3)  # type: ignore[arg-type]
        d = talib.EMA(k, timeperiod=3)
        j = 3 * k - 2 * d

        k_val = k[-1] if k[-1] is not None and not np.isnan(k[-1]) else None
        d_val = d[-1] if d[-1] is not None and not np.isnan(d[-1]) else None
        j_val = j[-1] if j[-1] is not None and not np.isnan(j[-1]) else None

        # 判断信号
        signal = "neutral"
        signal_text = "中性"
        signal_type = "neutral"

        if k_val is not None and d_val is not None:
            if k_val > 80 and d_val > 80:
                signal = "overbought"
                signal_text = "超买"
                signal_type = "sell"
            elif k_val < 20 and d_val < 20:
                signal = "oversold"
                signal_text = "超卖"
                signal_type = "buy"
            elif k_val > d_val:
                signal = "golden_cross"
                signal_text = "K>D"
                signal_type = "buy"
            else:
                signal = "death_cross"
                signal_text = "K<D"
                signal_type = "sell"

        return KDJData(
            k=round(k_val, 2) if k_val else None,
            d=round(d_val, 2) if d_val else None,
            j=round(j_val, 2) if j_val else None,
            signal=signal,
            signal_text=signal_text,
            signal_type=signal_type,
        )

    @staticmethod
    def _calculate_rsi(close: NDArray[np.float64]) -> RSIData:
        """计算RSI"""
        rsi6 = talib.RSI(close, timeperiod=6)[-1] if len(close) >= 6 else None
        rsi12 = talib.RSI(close, timeperiod=12)[-1] if len(close) >= 12 else None
        rsi24 = talib.RSI(close, timeperiod=24)[-1] if len(close) >= 24 else None

        # 判断信号
        signal = "neutral"
        signal_text = "中性"
        signal_type = "neutral"

        if rsi6 is not None and not np.isnan(rsi6):
            if rsi6 > 70:
                signal = "overbought"
                signal_text = "超买"
                signal_type = "sell"
            elif rsi6 < 30:
                signal = "oversold"
                signal_text = "超卖"
                signal_type = "buy"
            elif rsi6 > 50:
                signal = "strong"
                signal_text = "强势"
                signal_type = "buy"
            else:
                signal = "weak"
                signal_text = "弱势"
                signal_type = "sell"

        return RSIData(
            rsi6=round(rsi6, 2) if rsi6 is not None and not np.isnan(rsi6) else None,
            rsi12=round(rsi12, 2) if rsi12 is not None and not np.isnan(rsi12) else None,
            rsi24=round(rsi24, 2) if rsi24 is not None and not np.isnan(rsi24) else None,
            signal=signal,
            signal_text=signal_text,
            signal_type=signal_type,
        )

    @staticmethod
    def _calculate_boll(close: NDArray[np.float64]) -> BOLLData:
        """计算布林带"""
        if len(close) < 20:
            return BOLLData()

        upper, middle, lower = talib.BBANDS(
            close, timeperiod=20, nbdevup=2, nbdevdn=2, matype=0  # type: ignore[arg-type]
        )

        up_val = upper[-1] if upper[-1] is not None and not np.isnan(upper[-1]) else None
        mid_val = middle[-1] if middle[-1] is not None and not np.isnan(middle[-1]) else None
        low_val = lower[-1] if lower[-1] is not None and not np.isnan(lower[-1]) else None
        close_val = close[-1]

        # 判断位置
        position = "middle"
        if up_val and close_val > up_val:
            position = "upper"
        elif low_val and close_val < low_val:
            position = "lower"

        return BOLLData(
            up=round(up_val, 2) if up_val else None,
            mid=round(mid_val, 2) if mid_val else None,
            low=round(low_val, 2) if low_val else None,
            position=position,
        )

    @staticmethod
    def calculate_trend(df: pd.DataFrame, indicators: IndicatorResult) -> Dict[str, Any]:
        """
        计算趋势分析

        Returns:
            {
                "short_term": "UP"/"DOWN"/"CONSOLIDATION",
                "medium_term": "UP"/"DOWN"/"CONSOLIDATION",
                "strength": 0-100,
                "support_levels": [],
                "resistance_levels": [],
            }
        """
        if df.empty or len(df) < 20:
            return {
                "short_term": "CONSOLIDATION",
                "medium_term": "CONSOLIDATION",
                "strength": 50,
                "support_levels": [],
                "resistance_levels": [],
            }

        close = df["close"].values
        current_price = close[-1]

        # 短期趋势（5-10日）
        short_ma5 = df["close"].rolling(5).mean().iloc[-1]
        short_ma10 = df["close"].rolling(10).mean().iloc[-1]

        short_term = "CONSOLIDATION"
        if current_price > short_ma5 > short_ma10:
            short_term = "UP"
        elif current_price < short_ma5 < short_ma10:
            short_term = "DOWN"

        # 中期趋势（20-60日）
        medium_ma20 = df["close"].rolling(20).mean().iloc[-1]
        medium_ma60 = df["close"].rolling(60).mean().iloc[-1] if len(df) >= 60 else None

        medium_term = "CONSOLIDATION"
        if medium_ma60 is not None:
            if current_price > medium_ma20 > medium_ma60:
                medium_term = "UP"
            elif current_price < medium_ma20 < medium_ma60:
                medium_term = "DOWN"
        else:
            if current_price > medium_ma20:
                medium_term = "UP"
            elif current_price < medium_ma20:
                medium_term = "DOWN"

        # 趋势强度（基于多个指标）
        strength = 50

        # MA多头排列加分
        if indicators.ma.ma5 and indicators.ma.ma10 and indicators.ma.ma20:
            if indicators.ma.ma5 > indicators.ma.ma10 > indicators.ma.ma20:
                strength += 15
            elif indicators.ma.ma5 < indicators.ma.ma10 < indicators.ma.ma20:
                strength -= 15

        # MACD加分
        if indicators.macd.signal == "golden_cross":
            strength += 10
        elif indicators.macd.signal == "death_cross":
            strength -= 10

        # RSI加分
        if indicators.rsi.rsi6:
            if 40 < indicators.rsi.rsi6 < 60:
                strength += 5
            elif indicators.rsi.rsi6 > 70:
                strength -= 5
            elif indicators.rsi.rsi6 < 30:
                strength += 5

        # 限制范围
        strength = max(0, min(100, strength))

        # 支撑压力位
        support_levels = []
        resistance_levels = []

        # 基于布林带
        if indicators.boll.low:
            support_levels.append(round(indicators.boll.low, 2))
        if indicators.boll.up:
            resistance_levels.append(round(indicators.boll.up, 2))

        # 基于均线
        if indicators.ma.ma20:
            if current_price > indicators.ma.ma20:
                support_levels.append(round(indicators.ma.ma20, 2))
            else:
                resistance_levels.append(round(indicators.ma.ma20, 2))

        if indicators.ma.ma60:
            if current_price > indicators.ma.ma60:
                support_levels.append(round(indicators.ma.ma60, 2))
            else:
                resistance_levels.append(round(indicators.ma.ma60, 2))

        # 排序
        support_levels = sorted(support_levels, reverse=True)
        resistance_levels = sorted(resistance_levels)

        return {
            "short_term": short_term,
            "medium_term": medium_term,
            "strength": strength,
            "support_levels": support_levels[:3],  # 最多3个
            "resistance_levels": resistance_levels[:3],
        }
