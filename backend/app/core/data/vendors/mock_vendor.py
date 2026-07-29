"""Mock 数据供应商，用于测试和降级."""

from datetime import date, datetime, timedelta
from typing import Any, List, Optional

import pandas as pd
from app.core.data.vendors.base import BaseDataVendor


class MockVendor(BaseDataVendor):
    """Mock 数据供应商."""

    name = "mock"

    def get_stock_list(self) -> pd.DataFrame:
        """获取股票列表."""
        return pd.DataFrame(
            {
                "code": ["000001", "600000"],
                "name": ["平安银行", "浦发银行"],
                "exchange": ["SZ", "SH"],
            }
        )

    def get_daily_data(
        self,
        code: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 365,
    ) -> pd.DataFrame:
        """获取日K线数据."""
        end = datetime.now()
        start = end - timedelta(days=60)
        dates = pd.date_range(start=start, end=end, freq="B")

        data = []
        base_price = 10.0
        for i, d in enumerate(dates):
            price = base_price + i * 0.05
            data.append(
                {
                    "date": d.strftime("%Y-%m-%d"),
                    "open": price - 0.1,
                    "close": price,
                    "high": price + 0.1,
                    "low": price - 0.15,
                    "volume": 1000000 + i * 1000,
                    "amount": (1000000 + i * 1000) * price,
                    "amplitude": 2.5,
                    "change_percent": 0.5,
                    "change_amount": 0.05,
                    "turnover_rate": 1.0,
                }
            )

        return pd.DataFrame(data)

    def get_realtime_quote(self, code: str) -> Optional[dict[str, Any]]:
        """获取实时行情."""
        return {
            "code": code,
            "name": f"股票{code}",
            "price": 10.5,
            "change_percent": 1.2,
            "volume": 1000000,
            "amount": 10500000.0,
        }

    def get_stock_news(self, code: str, limit: int = 5) -> List[dict[str, Any]]:
        """获取股票新闻."""
        return [
            {
                "title": f"{code} 测试新闻",
                "content": "这是一条测试新闻",
                "source": "Mock",
                "url": "",
                "publish_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        ]

    def get_fundamentals(self, code: str) -> dict[str, Any]:
        """获取基本面数据."""
        return {
            "code": code,
            "name": f"股票{code}",
            "pe_ttm": 15.0,
            "pb": 1.5,
            "total_market_value": 1000000000.0,
            "circulating_market_value": 800000000.0,
            "turnover_rate": 1.0,
        }

    def is_trading_day(self, check_date: Optional[date] = None) -> bool:
        """判断是否为交易日."""
        if check_date is None:
            check_date = date.today()
        return check_date.weekday() < 5
