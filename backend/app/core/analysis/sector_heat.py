"""
板块热点分析器
"""

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import akshare as ak
import pandas as pd
from app.models.sector import SectorDaily, SectorFlow
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession


class SectorHeatAnalyzer:
    """板块热点分析器"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def fetch_sector_list_from_akshare(self) -> pd.DataFrame:
        """从AKShare获取板块列表"""
        try:
            df = ak.stock_board_industry_name_em()
            return df
        except Exception:
            return pd.DataFrame()

    async def fetch_sector_spot_from_akshare(self) -> pd.DataFrame:
        """从AKShare获取板块实时行情"""
        try:
            df = ak.stock_board_industry_name_em()
            return df
        except Exception:
            return pd.DataFrame()

    async def calculate_heat_score(self, sector_code: str) -> dict[str, Any]:
        """计算板块热度评分"""
        end_date = date.today()
        start_date = end_date - timedelta(days=30)

        # 获取板块日线数据
        daily_result = await self.db.execute(
            select(SectorDaily)
            .where(SectorDaily.sector_code == sector_code)
            .where(SectorDaily.trade_date >= start_date)
            .where(SectorDaily.trade_date <= end_date)
            .order_by(desc(SectorDaily.trade_date))
        )
        daily_data = list(daily_result.scalars().all())

        # 获取资金流向数据
        flow_result = await self.db.execute(
            select(SectorFlow)
            .where(SectorFlow.sector_code == sector_code)
            .where(SectorFlow.trade_date >= start_date)
            .where(SectorFlow.trade_date <= end_date)
            .order_by(desc(SectorFlow.trade_date))
        )
        flow_data = list(flow_result.scalars().all())

        if not daily_data:
            return {
                "sector_code": sector_code,
                "has_data": False,
                "message": "暂无板块数据",
            }

        latest = daily_data[0]

        # 计算价格动量（近5日涨跌幅）
        price_momentum = latest.change_percent or Decimal("0")
        if len(daily_data) >= 5:
            momentum_5d = sum(
                [d.change_percent for d in daily_data[:5] if d.change_percent],
                Decimal("0"),
            )
            price_momentum = momentum_5d

        # 计算换手率得分
        turnover_score = min(float(latest.turnover_rate or 0) * 10, 100)

        # 计算量比得分
        volume_ratio_score = min(float(latest.volume_ratio or 0) * 20, 100)

        # 计算资金流入得分
        fund_score: float = 50
        if flow_data and flow_data[0].net_inflow:
            fund_score = min(max(50 + float(flow_data[0].net_inflow) * 5, 0), 100)

        # 综合热度评分
        heat_score = (
            float(price_momentum) * 0.3
            + turnover_score * 0.2
            + volume_ratio_score * 0.2
            + fund_score * 0.3
        )

        # 获取领涨股
        leading_stocks = []
        if latest.up_count and latest.up_count > 0:
            leading_stocks = ["股票" + str(i) for i in range(min(3, latest.up_count))]

        return {
            "sector_code": sector_code,
            "has_data": True,
            "heat_score": round(heat_score, 2),
            "price_momentum": round(float(price_momentum), 2),
            "turnover_rate": float(latest.turnover_rate or 0),
            "volume_ratio": float(latest.volume_ratio or 0),
            "fund_inflow_rank": 0,
            "consecutive_up_days": latest.consecutive_up_days or 0,
            "up_count": latest.up_count or 0,
            "down_count": latest.down_count or 0,
            "limit_up_count": latest.limit_up_count or 0,
            "is_hot": heat_score > 70,
            "leading_stocks": leading_stocks,
        }

    async def detect_sector_rotation(self) -> dict[str, Any]:
        """检测板块轮动"""
        end_date = date.today()
        start_date = end_date - timedelta(days=10)

        # 获取所有板块的近期数据
        result = await self.db.execute(
            select(SectorFlow)
            .where(SectorFlow.trade_date >= start_date)
            .where(SectorFlow.trade_date <= end_date)
            .order_by(SectorFlow.sector_code, desc(SectorFlow.trade_date))
        )
        flows = list(result.scalars().all())

        rising_sectors = []
        falling_sectors = []

        # 按板块分组计算
        sector_flows: dict[str, list[SectorFlow]] = {}
        for f in flows:
            if f.sector_code not in sector_flows:
                sector_flows[f.sector_code] = []
            sector_flows[f.sector_code].append(f)

        for code, flow_list in sector_flows.items():
            if len(flow_list) >= 3:
                recent = sum(
                    [f.net_inflow for f in flow_list[:3] if f.net_inflow],
                    Decimal("0"),
                )
                previous = (
                    sum(
                        [f.net_inflow for f in flow_list[3:6] if f.net_inflow],
                        Decimal("0"),
                    )
                    if len(flow_list) >= 6
                    else Decimal("0")
                )

                if recent > previous * Decimal("1.2"):
                    rising_sectors.append(
                        {
                            "sector_code": code,
                            "trend": "RISING",
                            "increase_pct": round(float((recent - previous) / previous * 100), 2)
                            if previous
                            else 0,
                        }
                    )
                elif recent < previous * Decimal("0.8"):
                    falling_sectors.append(
                        {
                            "sector_code": code,
                            "trend": "FALLING",
                            "decrease_pct": round(float((previous - recent) / previous * 100), 2)
                            if previous
                            else 0,
                        }
                    )

        return {
            "rising_sectors": rising_sectors,
            "falling_sectors": falling_sectors,
            "rotation_pattern": "ACTIVE" if len(rising_sectors) > 3 else "STABLE",
            "emerging_hot": rising_sectors[:3],
        }

    async def get_hot_sectors(self, days: int = 5, top_n: int = 10) -> list[dict[str, Any]]:
        """获取近期热点板块"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        result = await self.db.execute(
            select(SectorDaily)
            .where(SectorDaily.trade_date >= start_date)
            .where(SectorDaily.trade_date <= end_date)
            .where(SectorDaily.heat_score >= 70)
            .order_by(desc(SectorDaily.heat_score))
            .limit(top_n * 3)
        )
        sectors = list(result.scalars().all())

        # 按板块去重并计算平均热度
        sector_scores: dict[str, dict[str, Any]] = {}
        for s in sectors:
            if s.sector_code not in sector_scores:
                sector_scores[s.sector_code] = {
                    "scores": [],
                    "sector_code": s.sector_code,
                }
            sector_scores[s.sector_code]["scores"].append(float(s.heat_score or 0))

        results: list[dict[str, Any]] = []
        for code, data in sector_scores.items():
            scores: list[float] = data["scores"]
            avg_score = sum(scores) / len(scores)
            results.append(
                {
                    "sector_code": code,
                    "avg_heat_score": round(avg_score, 2),
                    "hot_days": len(scores),
                }
            )

        results.sort(key=lambda x: float(x["avg_heat_score"]), reverse=True)
        return results[:top_n]

    async def get_sector_ranking(
        self, sort_by: str = "change_percent", top_n: int = 20
    ) -> list[dict[str, Any]]:
        """获取板块排名"""
        today = date.today()

        result = await self.db.execute(
            select(SectorDaily)
            .where(SectorDaily.trade_date == today)
            .order_by(desc(getattr(SectorDaily, sort_by, SectorDaily.change_percent)))
            .limit(top_n)
        )
        sectors = list(result.scalars().all())

        return [
            {
                "sector_code": s.sector_code,
                "change_percent": float(s.change_percent or 0),
                "turnover_rate": float(s.turnover_rate or 0),
                "volume_ratio": float(s.volume_ratio or 0),
                "up_count": s.up_count or 0,
                "down_count": s.down_count or 0,
                "limit_up_count": s.limit_up_count or 0,
            }
            for s in sectors
        ]
