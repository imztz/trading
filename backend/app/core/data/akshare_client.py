"""AKShare 数据获取客户端（兼容包装）.

现在作为 DataVendorRouter 的兼容层存在，保留原有返回空值的错误处理行为。
新的代码建议直接使用 backend.app.core.data.interface.data_vendor_router。
"""

import logging
from datetime import date
from typing import Any, List, Optional

import pandas as pd
from app.core.data.interface import data_vendor_router

logger = logging.getLogger(__name__)


class AKShareClient:
    """AKShare 数据客户端兼容包装."""

    @staticmethod
    def get_stock_list() -> pd.DataFrame:
        """获取A股股票列表."""
        try:
            return data_vendor_router.get_stock_list()
        except Exception as e:
            logger.error(f"Failed to get stock list: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_daily_data(
        code: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 365,
    ) -> pd.DataFrame:
        """获取股票日K线数据."""
        try:
            return data_vendor_router.get_daily_data(
                code=code,
                start_date=start_date,
                end_date=end_date,
                limit=limit,
            )
        except Exception as e:
            logger.error(f"Failed to get daily data for {code}: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_realtime_quote(code: str) -> Optional[dict[str, Any]]:
        """获取股票实时行情."""
        try:
            return data_vendor_router.get_realtime_quote(code)
        except Exception as e:
            logger.error(f"Failed to get realtime quote for {code}: {e}")
            return None

    @staticmethod
    def get_stock_news(code: str, limit: int = 5) -> List[dict[str, Any]]:
        """获取股票相关新闻."""
        try:
            return data_vendor_router.get_stock_news(code, limit=limit)
        except Exception as e:
            logger.error(f"Failed to get news for {code}: {e}")
            return []

    @staticmethod
    def is_trading_day(check_date: Optional[date] = None) -> bool:
        """判断是否为交易日."""
        try:
            return data_vendor_router.is_trading_day(check_date)
        except Exception as e:
            logger.error(f"Failed to check trading day: {e}")
            if check_date is None:
                check_date = date.today()
            return check_date.weekday() < 5


akshare_client = AKShareClient()
