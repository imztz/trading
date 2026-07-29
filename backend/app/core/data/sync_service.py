"""
数据同步服务
从 AKShare 获取数据并保存到数据库
"""

import logging
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any, Dict, List, Optional

import pandas as pd
from app.core.analysis.indicators import IndicatorCalculator
from app.core.data.akshare_client import AKShareClient
from app.models.stock import Stock, StockDailyData, StockIndicator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


class DataSyncService:
    """数据同步服务"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.ak_client = AKShareClient()

    async def sync_stock_list(self) -> int:
        """
        同步股票列表

        Returns:
            新增股票数量
        """
        logger.info("开始同步股票列表...")

        # 获取所有股票
        df = self.ak_client.get_stock_list()
        if df.empty:
            logger.warning("获取股票列表失败")
            return 0

        # 获取现有股票代码
        result = await self.db.execute(select(Stock.code))
        existing_codes = {row[0] for row in result.all()}

        # 添加新股票
        new_count = 0
        for _, row in df.iterrows():
            code = row["code"]
            if code not in existing_codes:
                stock = Stock(
                    code=code,
                    name=row["name"],
                )
                self.db.add(stock)
                new_count += 1

        await self.db.commit()
        logger.info(f"股票列表同步完成，新增 {new_count} 只股票")
        return new_count

    async def sync_daily_data(
        self,
        stock_code: str,
        days: int = 365,
    ) -> int:
        """
        同步股票日K线数据

        Args:
            stock_code: 股票代码
            days: 获取天数

        Returns:
            新增数据条数
        """
        logger.info(f"同步 {stock_code} 的日K数据...")

        # 计算日期范围
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        # 从 AKShare 获取数据
        df = self.ak_client.get_daily_data(
            code=stock_code,
            start_date=start_date.strftime("%Y-%m-%d"),
            end_date=end_date.strftime("%Y-%m-%d"),
        )

        if df.empty:
            logger.warning(f"{stock_code} 未获取到数据")
            return 0

        # 获取已存在的日期
        result = await self.db.execute(
            select(StockDailyData.trade_date).where(StockDailyData.stock_code == stock_code)
        )
        existing_dates = {row[0] for row in result.all()}

        # 添加新数据
        new_count = 0
        for _, row in df.iterrows():
            trade_date = pd.to_datetime(row["date"]).date()

            if trade_date in existing_dates:
                continue

            daily_data = StockDailyData(
                stock_code=stock_code,
                trade_date=trade_date,
                open_price=self._safe_decimal(row["open"]),
                high_price=self._safe_decimal(row["high"]),
                low_price=self._safe_decimal(row["low"]),
                close_price=self._safe_decimal(row["close"]),
                volume=self._safe_int(row["volume"]),
                amount=self._safe_decimal(row["amount"]),
                amplitude=self._safe_decimal(row.get("amplitude")),
                change_percent=self._safe_decimal(row.get("change_percent")),
                change_amount=self._safe_decimal(row.get("change_amount")),
                turnover_rate=self._safe_decimal(row.get("turnover_rate")),
            )
            self.db.add(daily_data)
            new_count += 1

        await self.db.commit()
        logger.info(f"{stock_code} 日K数据同步完成，新增 {new_count} 条")
        return new_count

    async def calculate_and_save_indicators(
        self,
        stock_code: str,
        days: int = 60,
    ) -> int:
        """
        计算并保存技术指标

        Args:
            stock_code: 股票代码
            days: 计算天数

        Returns:
            更新指标条数
        """
        logger.info(f"计算 {stock_code} 的技术指标...")

        # 获取日K数据
        result = await self.db.execute(
            select(StockDailyData)
            .where(StockDailyData.stock_code == stock_code)
            .order_by(StockDailyData.trade_date.desc())
            .limit(days)
        )
        daily_data = result.scalars().all()

        if len(daily_data) < 60:
            logger.warning(f"{stock_code} 数据不足，需要至少60条，当前{len(daily_data)}条")
            return 0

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
        df = df.sort_values("date")  # 按日期正序

        # 计算指标
        indicators_result = IndicatorCalculator.calculate_all(df)
        if not indicators_result:
            logger.warning(f"{stock_code} 指标计算失败")
            return 0

        # 获取最近需要更新指标的日期
        latest_date = daily_data[0].trade_date

        # 检查是否已存在
        indicator_result = await self.db.execute(
            select(StockIndicator).where(
                StockIndicator.stock_code == stock_code, StockIndicator.trade_date == latest_date
            )
        )
        existing: Optional[StockIndicator] = indicator_result.scalar_one_or_none()

        if existing:
            # 更新现有指标
            indicator = existing
        else:
            # 创建新指标
            indicator = StockIndicator(
                stock_code=stock_code,
                trade_date=latest_date,
            )
            self.db.add(indicator)

        # 填充指标数据
        indicator.ma5 = self._safe_decimal(indicators_result.ma.ma5)
        indicator.ma10 = self._safe_decimal(indicators_result.ma.ma10)
        indicator.ma20 = self._safe_decimal(indicators_result.ma.ma20)
        indicator.ma60 = self._safe_decimal(indicators_result.ma.ma60)

        indicator.macd_dif = self._safe_decimal(indicators_result.macd.dif)
        indicator.macd_dea = self._safe_decimal(indicators_result.macd.dea)
        indicator.macd_bar = self._safe_decimal(indicators_result.macd.bar)
        indicator.macd_signal = indicators_result.macd.signal

        indicator.kdj_k = self._safe_decimal(indicators_result.kdj.k)
        indicator.kdj_d = self._safe_decimal(indicators_result.kdj.d)
        indicator.kdj_j = self._safe_decimal(indicators_result.kdj.j)
        indicator.kdj_signal = indicators_result.kdj.signal

        indicator.rsi6 = self._safe_decimal(indicators_result.rsi.rsi6)
        indicator.rsi12 = self._safe_decimal(indicators_result.rsi.rsi12)
        indicator.rsi24 = self._safe_decimal(indicators_result.rsi.rsi24)
        indicator.rsi_signal = indicators_result.rsi.signal

        indicator.boll_up = self._safe_decimal(indicators_result.boll.up)
        indicator.boll_mid = self._safe_decimal(indicators_result.boll.mid)
        indicator.boll_low = self._safe_decimal(indicators_result.boll.low)
        indicator.boll_position = indicators_result.boll.position

        await self.db.commit()
        logger.info(f"{stock_code} 技术指标计算完成")
        return 1

    async def sync_all_for_stock(self, stock_code: str) -> bool:
        """
        同步单个股票的所有数据

        Args:
            stock_code: 股票代码

        Returns:
            是否成功
        """
        try:
            # 同步日K数据
            await self.sync_daily_data(stock_code)

            # 计算技术指标
            await self.calculate_and_save_indicators(stock_code)

            return True
        except Exception as e:
            logger.error(f"同步 {stock_code} 失败: {e}")
            return False

    async def sync_subscribed_stocks(self, user_id: int) -> Dict[str, List[str]]:
        """
        同步用户订阅的所有股票数据

        Args:
            user_id: 用户ID

        Returns:
            {"success": [], "failed": []}
        """
        from app.models.subscription import Subscription

        # 获取用户订阅的股票
        result = await self.db.execute(
            select(Subscription.stock_code).where(Subscription.user_id == user_id)
        )
        stock_codes = [row[0] for row in result.all()]

        if not stock_codes:
            logger.info(f"用户 {user_id} 没有订阅股票")
            return {"success": [], "failed": []}

        # 同步每只股票
        success = []
        failed = []

        for code in stock_codes:
            if await self.sync_all_for_stock(code):
                success.append(code)
            else:
                failed.append(code)

        return {
            "success": success,
            "failed": failed,
        }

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
    def _safe_decimal(value: Any) -> Optional[Decimal]:
        """安全转换为 Decimal"""
        if value is None or pd.isna(value):
            return None
        try:
            return Decimal(str(value))
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _safe_int(value: Any) -> Optional[int]:
        """安全转换为 int"""
        if value is None or pd.isna(value):
            return None
        try:
            return int(value)
        except (ValueError, TypeError):
            return None
