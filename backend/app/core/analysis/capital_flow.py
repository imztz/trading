"""
资金流向分析器
"""

from datetime import date, timedelta
from decimal import Decimal
from typing import Any, Optional

import akshare as ak
import pandas as pd
from app.models.capital_flow import CapitalFlow
from app.models.sector import SectorFlow
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession


class CapitalFlowAnalyzer:
    """资金流向分析器"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def fetch_stock_flow_from_akshare(
        self, stock_code: str, trade_date: date
    ) -> Optional[dict[str, Any]]:
        """从AKShare获取个股资金流向"""
        try:
            # 获取个股资金流向数据
            df = ak.stock_individual_fund_flow(stock=stock_code, market="sh")
            if df.empty:
                return None

            # 筛选指定日期
            df["日期"] = pd.to_datetime(df["日期"]).dt.date
            row = df[df["日期"] == trade_date]
            if row.empty:
                return None

            data = row.iloc[0]
            return {
                "main_inflow": Decimal(str(data.get("主力净流入", 0))) * 10000,
                "main_outflow": Decimal("0"),
                "main_net": Decimal(str(data.get("主力净流入", 0))) * 10000,
                "retail_inflow": Decimal(str(data.get("散户净流入", 0))) * 10000,
                "retail_outflow": Decimal("0"),
                "retail_net": Decimal(str(data.get("散户净流入", 0))) * 10000,
                "large_net": Decimal(str(data.get("大单净流入", 0))) * 10000,
                "medium_net": Decimal(str(data.get("中单净流入", 0))) * 10000,
                "small_net": Decimal(str(data.get("小单净流入", 0))) * 10000,
            }
        except Exception:
            return None

    async def save_capital_flow(self, flow_data: CapitalFlow) -> None:
        """保存资金流向数据"""
        self.db.add(flow_data)
        await self.db.commit()

    async def get_stock_flow(self, stock_code: str, days: int = 20) -> list[CapitalFlow]:
        """获取个股历史资金流向"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        result = await self.db.execute(
            select(CapitalFlow)
            .where(CapitalFlow.stock_code == stock_code)
            .where(CapitalFlow.trade_date >= start_date)
            .where(CapitalFlow.trade_date <= end_date)
            .order_by(desc(CapitalFlow.trade_date))
        )
        return list(result.scalars().all())

    async def analyze_stock_flow(self, stock_code: str, days: int = 20) -> dict[str, Any]:
        """分析个股资金流向"""
        flows = await self.get_stock_flow(stock_code, days)

        if not flows:
            return {
                "stock_code": stock_code,
                "has_data": False,
                "message": "暂无资金流向数据",
            }

        # 计算趋势
        net_1d: Decimal = (flows[0].main_net or Decimal("0")) if flows else Decimal("0")
        net_3d: Decimal = (
            sum(
                [f.main_net for f in flows[:3] if f.main_net],
                Decimal("0"),
            )
            if len(flows) >= 3
            else Decimal("0")
        )
        net_5d: Decimal = (
            sum(
                [f.main_net for f in flows[:5] if f.main_net],
                Decimal("0"),
            )
            if len(flows) >= 5
            else Decimal("0")
        )
        net_10d: Decimal = (
            sum(
                [f.main_net for f in flows[:10] if f.main_net],
                Decimal("0"),
            )
            if len(flows) >= 10
            else Decimal("0")
        )
        net_20d: Decimal = (
            sum(
                [f.main_net for f in flows[:20] if f.main_net],
                Decimal("0"),
            )
            if len(flows) >= 20
            else Decimal("0")
        )

        # 判断信号
        zero = Decimal("0")
        signal = "NEUTRAL"
        if net_5d > zero and net_1d > zero:
            signal = "STRONG_INFLOW"
        elif net_5d > zero:
            signal = "INFLOW"
        elif net_5d < zero and net_1d < zero:
            signal = "STRONG_OUTFLOW"
        elif net_5d < zero:
            signal = "OUTFLOW"

        latest = flows[0]

        return {
            "stock_code": stock_code,
            "has_data": True,
            "latest_date": latest.trade_date.isoformat(),
            "main_force": {
                "inflow": float(latest.main_inflow) if latest.main_inflow else 0,
                "outflow": float(latest.main_outflow) if latest.main_outflow else 0,
                "net": float(latest.main_net) if latest.main_net else 0,
            },
            "retail": {
                "inflow": float(latest.retail_inflow) if latest.retail_inflow else 0,
                "outflow": float(latest.retail_outflow) if latest.retail_outflow else 0,
                "net": float(latest.retail_net) if latest.retail_net else 0,
            },
            "orders": {
                "large_net": float(latest.large_net) if latest.large_net else 0,
                "medium_net": float(latest.medium_net) if latest.medium_net else 0,
                "small_net": float(latest.small_net) if latest.small_net else 0,
            },
            "trend": {
                "1d": float(net_1d),
                "3d": float(net_3d),
                "5d": float(net_5d),
                "10d": float(net_10d),
                "20d": float(net_20d),
            },
            "signal": signal,
            "intensity": float(latest.intensity) if latest.intensity else 0,
        }

    async def fetch_sector_flow_from_akshare(self, sector_type: str = "industry") -> pd.DataFrame:
        """从AKShare获取板块资金流向"""
        try:
            if sector_type == "industry":
                df = ak.stock_sector_fund_flow_rank(indicator="今日", sector_type="行业资金流")
            else:
                df = ak.stock_sector_fund_flow_rank(indicator="今日", sector_type="概念资金流")
            return df
        except Exception:
            return pd.DataFrame()

    async def get_sector_flow_ranking(
        self, sector_type: str = "industry", top_n: int = 20
    ) -> list[dict[str, Any]]:
        """获取板块资金流向排名"""
        df = await self.fetch_sector_flow_from_akshare(sector_type)
        if df.empty:
            return []

        results = []
        for _, row in df.head(top_n).iterrows():
            results.append(
                {
                    "rank": int(row.get("序号", 0)),
                    "sector_name": str(row.get("名称", "")),
                    "change_pct": float(row.get("涨跌幅", 0)),
                    "net_inflow": float(row.get("主力净流入", 0)),
                    "main_force_pct": float(row.get("主力净流入占比", 0)),
                }
            )

        return results

    async def analyze_sector_flow(self, sector_code: str, period: str = "1m") -> dict[str, Any]:
        """分析板块资金流向"""
        days_map = {"1d": 1, "1w": 5, "1m": 20, "3m": 60}
        days = days_map.get(period, 20)

        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        result = await self.db.execute(
            select(SectorFlow)
            .where(SectorFlow.sector_code == sector_code)
            .where(SectorFlow.trade_date >= start_date)
            .where(SectorFlow.trade_date <= end_date)
            .order_by(desc(SectorFlow.trade_date))
        )
        flows = list(result.scalars().all())

        if not flows:
            return {
                "sector_code": sector_code,
                "has_data": False,
                "message": "暂无板块资金流向数据",
            }

        total_inflow = sum(
            [f.net_inflow for f in flows if f.net_inflow],
            Decimal("0"),
        )

        return {
            "sector_code": sector_code,
            "has_data": True,
            "period": period,
            "total_net_inflow": float(total_inflow),
            "daily_average": float(total_inflow / len(flows)) if flows else 0,
            "consecutive_inflow_days": flows[0].consecutive_inflow_days if flows else 0,
        }

    def calculate_flow_intensity(self, net_amount: Decimal, turnover: Decimal) -> Decimal:
        """计算资金强度 = 净流入 / 成交额"""
        if turnover == 0:
            return Decimal("0")
        return (net_amount / turnover).quantize(Decimal("0.0001"))
