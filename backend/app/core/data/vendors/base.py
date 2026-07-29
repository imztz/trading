"""数据供应商基类."""

from abc import ABC, abstractmethod
from datetime import date
from typing import Any, List, Optional

import pandas as pd


class BaseDataVendor(ABC):
    """数据供应商抽象基类."""

    name: str = "base"

    @abstractmethod
    def get_stock_list(self) -> pd.DataFrame:
        """获取股票列表."""

    @abstractmethod
    def get_daily_data(
        self,
        code: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 365,
    ) -> pd.DataFrame:
        """获取日K线数据."""

    @abstractmethod
    def get_realtime_quote(self, code: str) -> Optional[dict[str, Any]]:
        """获取实时行情."""

    @abstractmethod
    def get_stock_news(self, code: str, limit: int = 5) -> List[dict[str, Any]]:
        """获取股票新闻."""

    @abstractmethod
    def get_fundamentals(self, code: str) -> dict[str, Any]:
        """获取基本面数据."""

    @abstractmethod
    def is_trading_day(self, check_date: Optional[date] = None) -> bool:
        """判断是否为交易日."""
