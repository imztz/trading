"""
量价配合分析器
"""

from datetime import date, timedelta
from typing import Any

import numpy as np
import pandas as pd
from app.models.stock import StockDailyData
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class VolumePriceAnalyzer:
    """量价配合分析器"""

    PATTERNS = {
        "VOLUME_PRICE_RISE": "量价齐升",
        "VOLUME_RISE_PRICE_FLAT": "量增价平",
        "VOLUME_FALL_PRICE_RISE": "量缩价涨",
        "VOLUME_PRICE_FALL": "量价齐跌",
        "LIMIT_UP_SHRINK": "涨停缩量",
        "LIMIT_UP_EXPAND": "涨停放量",
        "EXTREME_SHRINK": "极端缩量",
    }

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_stock_data(
        self,
        stock_code: str,
        days: int = 60,
    ) -> pd.DataFrame:
        """获取股票历史数据"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        result = await self.db.execute(
            select(StockDailyData)
            .where(StockDailyData.stock_code == stock_code)
            .where(StockDailyData.trade_date >= start_date)
            .where(StockDailyData.trade_date <= end_date)
            .order_by(StockDailyData.trade_date)
        )
        data = list(result.scalars().all())

        if not data:
            return pd.DataFrame()

        df_data = [
            {
                "trade_date": d.trade_date,
                "open": float(d.open_price) if d.open_price else 0,
                "high": float(d.high_price) if d.high_price else 0,
                "low": float(d.low_price) if d.low_price else 0,
                "close": float(d.close_price) if d.close_price else 0,
                "volume": float(d.volume) if d.volume else 0,
                "amount": float(d.amount) if d.amount else 0,
                "turnover_rate": float(d.turnover_rate) if d.turnover_rate else 0,
            }
            for d in data
        ]
        return pd.DataFrame(df_data)

    async def analyze_volume_price_relationship(
        self,
        stock_code: str,
    ) -> dict[str, Any]:
        """分析量价关系"""
        df = await self.get_stock_data(stock_code, days=20)
        if df.empty or len(df) < 5:
            return {"error": "数据不足"}

        # 计算趋势
        df["price_change"] = df["close"].pct_change()
        df["volume_change"] = df["volume"].pct_change()

        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) >= 2 else latest

        price_trend = (
            "UP"
            if latest["close"] > prev["close"]
            else "DOWN"
            if latest["close"] < prev["close"]
            else "FLAT"
        )
        volume_trend = (
            "UP"
            if latest["volume"] > prev["volume"] * 1.2
            else "DOWN"
            if latest["volume"] < prev["volume"] * 0.8
            else "FLAT"
        )

        # 判断量价形态
        pattern = self._identify_pattern(
            price_trend,
            volume_trend,
            latest["price_change"] * 100 if not pd.isna(latest["price_change"]) else 0,
        )

        # 计算健康度
        health_score = self._calculate_health_score(df)

        return {
            "stock_code": stock_code,
            "pattern": pattern,
            "pattern_name": self.PATTERNS.get(pattern, "未知"),
            "price_trend": price_trend,
            "volume_trend": volume_trend,
            "latest_volume": int(latest["volume"]),
            "latest_price": round(float(latest["close"]), 2),
            "volume_vs_avg": round(float(latest["volume"] / df["volume"].mean()), 2),
            "health_score": health_score,
            "relationship": self._describe_relationship(pattern),
        }

    def _identify_pattern(
        self,
        price_trend: str,
        volume_trend: str,
        price_change_pct: float,
    ) -> str:
        """识别量价形态"""
        if price_change_pct > 9.5:
            if volume_trend == "DOWN":
                return "LIMIT_UP_SHRINK"
            else:
                return "LIMIT_UP_EXPAND"

        if price_trend == "UP" and volume_trend == "UP":
            return "VOLUME_PRICE_RISE"
        elif price_trend == "FLAT" and volume_trend == "UP":
            return "VOLUME_RISE_PRICE_FLAT"
        elif price_trend == "UP" and volume_trend == "DOWN":
            return "VOLUME_FALL_PRICE_RISE"
        elif price_trend == "DOWN" and volume_trend == "DOWN":
            return "VOLUME_PRICE_FALL"

        return "UNKNOWN"

    def _describe_relationship(self, pattern: str) -> str:
        """描述量价关系"""
        descriptions = {
            "VOLUME_PRICE_RISE": "量价配合良好，上涨动能充足",
            "VOLUME_RISE_PRICE_FLAT": "量增价平，可能变盘",
            "VOLUME_FALL_PRICE_RISE": "量缩价涨，上涨乏力",
            "VOLUME_PRICE_FALL": "量价齐跌，下跌动能释放",
            "LIMIT_UP_SHRINK": "涨停缩量，筹码锁定良好",
            "LIMIT_UP_EXPAND": "涨停放量，注意出货风险",
            "EXTREME_SHRINK": "极端缩量，地量地价",
        }
        return descriptions.get(pattern, "量价关系一般")

    def _calculate_health_score(self, df: pd.DataFrame) -> int:
        """计算量价健康度评分"""
        if len(df) < 10:
            return 50

        score = 50

        # 近5日量价配合
        recent = df.tail(5)
        price_up_days = sum(recent["close"].diff() > 0)
        volume_up_days = sum(recent["volume"].diff() > 0)

        if price_up_days >= 3 and volume_up_days >= 3:
            score += 20
        elif price_up_days >= 3 and volume_up_days < 2:
            score -= 10

        # 换手率适中加分
        avg_turnover = df["turnover_rate"].mean()
        if 2 <= avg_turnover <= 10:
            score += 10
        elif avg_turnover > 20:
            score -= 5

        return min(100, max(0, score))

    async def detect_divergence(
        self,
        stock_code: str,
    ) -> dict[str, Any]:
        """检测量价背离"""
        df = await self.get_stock_data(stock_code, days=30)
        if df.empty or len(df) < 10:
            return {"error": "数据不足"}

        # 计算价格高点和成交量
        df["price_high"] = df["high"].rolling(window=5).max()
        df["volume_high"] = df["volume"].rolling(window=5).max()

        # 检测顶背离
        top_divergence = False
        recent = df.tail(10)

        price_high_idx = recent["close"].idxmax()
        volume_at_price_high = recent.loc[price_high_idx, "volume"]

        # 价格创新高但成交量萎缩
        if len(recent) >= 5:
            prev_period = df.iloc[-20:-10]
            if len(prev_period) > 0:
                prev_price_high = prev_period["close"].max()
                prev_volume_high = prev_period.loc[prev_period["close"].idxmax(), "volume"]

                if (
                    recent["close"].max() > prev_price_high * 1.02
                    and volume_at_price_high < prev_volume_high * 0.8
                ):
                    top_divergence = True

        # 检测底背离
        bottom_divergence = False
        price_low_idx = recent["close"].idxmin()
        volume_at_price_low = recent.loc[price_low_idx, "volume"]

        if len(recent) >= 5:
            prev_period = df.iloc[-20:-10]
            if len(prev_period) > 0:
                prev_price_low = prev_period["close"].min()
                prev_volume_low = prev_period.loc[prev_period["close"].idxmin(), "volume"]

                if (
                    recent["close"].min() < prev_price_low * 0.98
                    and volume_at_price_low < prev_volume_low * 0.9
                ):
                    bottom_divergence = True

        divergence_type = "NONE"
        if top_divergence:
            divergence_type = "TOP"
        elif bottom_divergence:
            divergence_type = "BOTTOM"

        return {
            "stock_code": stock_code,
            "has_divergence": divergence_type != "NONE",
            "divergence_type": divergence_type,
            "strength": 70 if divergence_type != "NONE" else 0,
            "description": self._describe_divergence(divergence_type),
        }

    def _describe_divergence(self, divergence_type: str) -> str:
        """描述背离情况"""
        if divergence_type == "TOP":
            return "价格创新高但成交量萎缩，可能出现顶部背离"
        elif divergence_type == "BOTTOM":
            return "价格创新低但成交量萎缩，可能出现底部背离"
        return "未发现明显量价背离"

    async def analyze_chip_distribution(
        self,
        stock_code: str,
    ) -> dict[str, Any]:
        """分析筹码分布"""
        df = await self.get_stock_data(stock_code, days=60)
        if df.empty:
            return {"error": "数据不足"}

        # 计算筹码集中度（简化版）
        prices = df["close"].values
        avg_price = np.mean(prices)
        std_price = np.std(prices)

        # 集中度 = 1 - (标准差 / 均价)
        concentration = max(0, min(100, (1 - std_price / avg_price) * 100))

        # 主力成本区（近期成交量加权平均）
        recent = df.tail(20)
        weighted_price = np.average(recent["close"], weights=recent["volume"])

        return {
            "stock_code": stock_code,
            "concentration": round(float(concentration), 2),
            "main_cost_zone": {
                "low": round(float(weighted_price * 0.95), 2),
                "high": round(float(weighted_price * 1.05), 2),
            },
            "avg_turnover_rate": round(float(df["turnover_rate"].mean()), 2),
        }
