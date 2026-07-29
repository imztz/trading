"""
股票数据服务
"""

from decimal import Decimal
from typing import List, Optional, Tuple, cast

from app.models.stock import Stock, StockDailyData
from app.schemas.stock import KLineData, StockCreate, StockResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


class StockService:
    """股票数据服务类"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_stocks(
        self,
        page: int = 1,
        size: int = 20,
        keyword: Optional[str] = None,
        industry: Optional[str] = None,
    ) -> Tuple[List[StockResponse], int]:
        """
        获取股票列表

        Args:
            page: 页码
            size: 每页数量
            keyword: 搜索关键词
            industry: 行业筛选

        Returns:
            (股票列表, 总数)
        """
        query = select(Stock).where(Stock.is_active.is_(True))

        if keyword:
            query = query.where(
                (Stock.code.ilike(f"%{keyword}%")) | (Stock.name.ilike(f"%{keyword}%"))
            )

        if industry:
            query = query.where(Stock.industry == industry)

        # 获取总数
        count_query = select(func.count()).select_from(query.subquery())
        total = await self.db.scalar(count_query) or 0

        # 分页
        query = query.offset((page - 1) * size).limit(size)
        result = await self.db.execute(query)
        stocks = result.scalars().all()

        stock_responses = [
            StockResponse(
                id=stock.id,
                code=stock.code,
                name=stock.name,
                full_name=stock.full_name,
                industry=stock.industry,
                sector=stock.sector,
                listing_date=stock.listing_date,
                is_active=stock.is_active,
            )
            for stock in stocks
        ]
        return stock_responses, total

    async def get_stock_by_code(self, code: str) -> Optional[Stock]:
        """
        根据代码获取股票
        """
        query = select(Stock).where(Stock.code == code)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def create_stock(self, stock_data: StockCreate) -> Stock:
        """
        创建股票
        """
        stock = Stock(**stock_data.model_dump())
        self.db.add(stock)
        await self.db.commit()
        await self.db.refresh(stock)
        return stock

    async def get_kline_data(
        self,
        code: str,
        period: str = "day",
        limit: int = 100,
    ) -> List[KLineData]:
        """
        获取K线数据

        Args:
            code: 股票代码
            period: 周期 (day/week/month)
            limit: 返回条数
        """
        query = (
            select(StockDailyData)
            .where(StockDailyData.stock_code == code)
            .order_by(StockDailyData.trade_date.desc())
            .limit(limit)
        )

        result = await self.db.execute(query)
        data = result.scalars().all()

        # 转换为K线数据格式
        kline_data = []
        for item in reversed(data):  # 按日期正序
            kline_data.append(
                KLineData(
                    date=item.trade_date,
                    open=cast(Decimal, item.open_price),
                    high=cast(Decimal, item.high_price),
                    low=cast(Decimal, item.low_price),
                    close=cast(Decimal, item.close_price),
                    volume=cast(int, item.volume),
                    amount=item.amount,
                )
            )

        return kline_data

    async def sync_stock_list(self) -> int:
        """
        同步股票列表（从AKShare）

        Returns:
            同步的股票数量
        """
        # TODO: 实现从AKShare获取股票列表并更新
        return 0
