"""
板块共振分析器
"""

from datetime import date, timedelta
from decimal import Decimal
from typing import Any, cast

import pandas as pd
from app.models.sector import SectorDaily
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession


class SectorResonanceAnalyzer:
    """板块共振分析器"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_sector_price_data(
        self,
        sector_codes: list[str],
        days: int = 20,
    ) -> pd.DataFrame:
        """获取板块价格数据"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        result = await self.db.execute(
            select(SectorDaily)
            .where(SectorDaily.sector_code.in_(sector_codes))
            .where(SectorDaily.trade_date >= start_date)
            .where(SectorDaily.trade_date <= end_date)
            .order_by(SectorDaily.sector_code, SectorDaily.trade_date)
        )
        data = list(result.scalars().all())

        if not data:
            return pd.DataFrame()

        # 转换为DataFrame
        df_data = [
            {
                "sector_code": d.sector_code,
                "trade_date": d.trade_date,
                "close_price": float(d.close_price) if d.close_price else 0,
                "change_percent": float(d.change_percent) if d.change_percent else 0,
            }
            for d in data
        ]
        return pd.DataFrame(df_data)

    async def build_correlation_matrix(
        self,
        sectors: list[str],
        period: str = "20d",
    ) -> dict[str, Any]:
        """构建板块相关性矩阵"""
        days = int(period.replace("d", "")) if "d" in period else 20

        df = await self.get_sector_price_data(sectors, days)
        if df.empty or len(df) < 5:
            return {"error": "数据不足"}

        # 透视表：行为日期，列为板块
        pivot = df.pivot(index="trade_date", columns="sector_code", values="change_percent")
        pivot = pivot.fillna(0)

        if len(pivot.columns) < 2:
            return {"error": "板块数量不足"}

        # 计算相关系数矩阵
        corr_matrix = pivot.corr()

        # 转换为字典格式
        matrix_dict = {}
        for col in corr_matrix.columns:
            matrix_dict[col] = {
                row: round(float(corr_matrix.loc[row, col]), 4)
                for row in corr_matrix.index
                if row != col
            }

        return {
            "sectors": list(corr_matrix.columns),
            "correlation_matrix": matrix_dict,
            "period": period,
        }

    async def detect_resonance(
        self,
        focus_sector: str,
        days: int = 5,
    ) -> dict[str, Any]:
        """检测板块共振"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        # 获取所有板块数据
        result = await self.db.execute(
            select(SectorDaily)
            .where(SectorDaily.trade_date >= start_date)
            .where(SectorDaily.trade_date <= end_date)
            .order_by(SectorDaily.sector_code, desc(SectorDaily.trade_date))
        )
        all_data = list(result.scalars().all())

        if not all_data:
            return {"error": "数据不足"}

        # 获取关注板块的数据
        focus_data = [d for d in all_data if d.sector_code == focus_sector]
        if not focus_data:
            return {"error": "关注板块无数据"}

        focus_latest = focus_data[0]
        focus_change = focus_latest.change_percent or Decimal("0")

        # 查找共振板块（同涨同跌）
        resonance_sectors: list[dict[str, Any]] = []
        sector_codes = list(set(d.sector_code for d in all_data))

        zero = Decimal("0")
        for code in sector_codes:
            if code == focus_sector:
                continue

            sector_data = [d for d in all_data if d.sector_code == code]
            if not sector_data:
                continue

            latest = sector_data[0]
            change = latest.change_percent or Decimal("0")

            # 判断共振（同方向变动）
            if (focus_change > zero and change > zero) or (focus_change < zero and change < zero):
                correlation = (
                    min(abs(float(focus_change)), abs(float(change)))
                    / max(abs(float(focus_change)), abs(float(change)))
                    if max(abs(float(focus_change)), abs(float(change))) > 0
                    else 0
                )

                resonance_sectors.append(
                    {
                        "sector_code": code,
                        "change_percent": round(float(change), 2),
                        "correlation": round(correlation, 4),
                    }
                )

        # 排序并取前5
        resonance_sectors.sort(key=lambda x: float(x["correlation"]), reverse=True)

        # 判断是否为龙头
        is_leader = True
        leader_sector = focus_sector

        for rs in resonance_sectors:
            if float(rs["change_percent"]) > float(focus_change):
                is_leader = False
                leader_sector = cast(str, rs["sector_code"])
                break

        return {
            "focus_sector": focus_sector,
            "focus_change": round(float(focus_change), 2),
            "resonance_sectors": resonance_sectors[:5],
            "resonance_count": len(resonance_sectors),
            "resonance_type": "UP" if focus_change > zero else "DOWN",
            "is_leader": is_leader,
            "leader_sector": leader_sector,
        }

    async def analyze_industry_chain(
        self,
        industry: str,
    ) -> dict[str, Any]:
        """分析产业链联动"""
        # 定义常见产业链关系
        chain_relations = {
            "新能源": {
                "upstream": ["锂矿", "钴矿", "稀土"],
                "downstream": ["新能源汽车", "储能"],
            },
            "芯片": {
                "upstream": ["半导体材料", "光刻胶"],
                "downstream": ["消费电子", "通信设备"],
            },
            "光伏": {
                "upstream": ["硅料", "光伏玻璃"],
                "downstream": ["光伏电站", "储能"],
            },
        }

        chain = chain_relations.get(industry, {"upstream": [], "downstream": []})

        return {
            "industry": industry,
            "upstream": chain["upstream"],
            "downstream": chain["downstream"],
            "linkage_strength": {},
            "synchronization": 0,
        }

    async def detect_sector_clusters(self, days: int = 3) -> list[dict[str, Any]]:
        """检测板块集群"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        result = await self.db.execute(
            select(SectorDaily)
            .where(SectorDaily.trade_date >= start_date)
            .where(SectorDaily.change_percent > 2)  # 涨幅超过2%
            .order_by(SectorDaily.trade_date)
        )
        data = list(result.scalars().all())

        if not data:
            return []

        # 按日期分组
        date_groups: dict[date, list[str]] = {}
        for d in data:
            if d.trade_date not in date_groups:
                date_groups[d.trade_date] = []
            date_groups[d.trade_date].append(d.sector_code)

        clusters = []
        for trade_date, sectors in date_groups.items():
            if len(sectors) >= 3:  # 至少3个板块同时上涨
                clusters.append(
                    {
                        "date": trade_date.isoformat(),
                        "sectors": sectors,
                        "count": len(sectors),
                    }
                )

        return sorted(clusters, key=lambda x: x["count"], reverse=True)
