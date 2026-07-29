"""数据供应商路由层."""

import logging
from datetime import date
from typing import Any, List, Optional

import pandas as pd
from app.config import settings
from app.core.data.exceptions import DataStaleError, DataUnavailableError, VendorNotConfiguredError
from app.core.data.vendors.akshare_vendor import AKShareVendor
from app.core.data.vendors.base import BaseDataVendor
from app.core.data.vendors.mock_vendor import MockVendor

logger = logging.getLogger(__name__)

VENDOR_REGISTRY: dict[str, type[BaseDataVendor]] = {
    "akshare": AKShareVendor,
    "mock": MockVendor,
}

DEFAULT_VENDOR_ORDER = ["akshare", "mock"]


class DataVendorRouter:
    """数据供应商路由器.

    支持多供应商链式回退和数据新鲜度检查。
    """

    def __init__(self, vendors: Optional[List[str]] = None):
        self.vendor_names = vendors or self._default_vendors()
        self._vendors: list[BaseDataVendor] = []
        self._init_vendors()

    def _default_vendors(self) -> list[str]:
        """获取默认供应商顺序."""
        configured = getattr(settings, "DATA_VENDORS", None)
        if configured:
            return [v.strip() for v in configured.split(",") if v.strip()]
        return DEFAULT_VENDOR_ORDER

    def _init_vendors(self) -> None:
        """初始化供应商实例."""
        for name in self.vendor_names:
            vendor_cls = VENDOR_REGISTRY.get(name)
            if not vendor_cls:
                logger.warning(f"未知的数据供应商: {name}，已跳过")
                continue
            self._vendors.append(vendor_cls())

        if not self._vendors:
            raise VendorNotConfiguredError("没有可用的数据供应商")

    def _route(self, method_name: str, *args: object, **kwargs: object) -> Any:
        """按顺序调用供应商方法，支持失败回退."""
        last_error: Optional[Exception] = None

        for vendor in self._vendors:
            try:
                method = getattr(vendor, method_name)
                return method(*args, **kwargs)
            except DataUnavailableError as e:
                last_error = e
                logger.warning(f"供应商 {vendor.name} 的 {method_name} 失败: {e}")
                continue
            except Exception as e:
                last_error = e
                logger.error(f"供应商 {vendor.name} 的 {method_name} 异常: {e}")
                continue

        raise DataUnavailableError(f"所有供应商都无法完成 {method_name}: {last_error}")

    def get_stock_list(self) -> pd.DataFrame:
        """获取股票列表."""
        return self._route("get_stock_list")

    def get_daily_data(
        self,
        code: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 365,
    ) -> pd.DataFrame:
        """获取日K线数据."""
        df = self._route(
            "get_daily_data",
            code=code,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
        )
        self._check_freshness(df)
        return df

    def get_realtime_quote(self, code: str) -> Optional[dict[str, Any]]:
        """获取实时行情."""
        return self._route("get_realtime_quote", code=code)

    def get_stock_news(self, code: str, limit: int = 5) -> List[dict[str, Any]]:
        """获取股票新闻."""
        return self._route("get_stock_news", code=code, limit=limit)

    def get_fundamentals(self, code: str) -> dict[str, Any]:
        """获取基本面数据."""
        return self._route("get_fundamentals", code=code)

    def is_trading_day(self, check_date: Optional[date] = None) -> bool:
        """判断是否为交易日."""
        return self._route("is_trading_day", check_date=check_date)

    def _check_freshness(self, df: pd.DataFrame, max_days: int = 30) -> None:
        """检查数据新鲜度.

        Args:
            df: 日K线DataFrame
            max_days: 最大允许的数据停留天数
        """
        if df.empty or "date" not in df.columns:
            return

        try:
            latest = pd.to_datetime(df["date"].iloc[-1])
            now = pd.Timestamp.now()
            if (now - latest).days > max_days:
                raise DataStaleError(f"数据过于陈旧，最新数据为 {latest.date()}，超过 {max_days} 天")
        except DataStaleError:
            raise
        except Exception as e:
            logger.warning(f"数据新鲜度检查失败: {e}")


data_vendor_router = DataVendorRouter()
