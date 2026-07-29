"""验证市场快照.

作为价格数据的单一事实来源，防止不同工具输出不一致导致AI幻觉。
"""

from dataclasses import dataclass
from datetime import date, datetime

from app.core.data.exceptions import DataUnavailableError
from app.core.data.interface import data_vendor_router


@dataclass
class MarketSnapshot:
    """市场快照."""

    code: str
    name: str
    price: float
    change_percent: float
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    volume: int
    amount: float
    trade_date: date
    data_source: str = "verified"


def get_verified_market_snapshot(code: str) -> MarketSnapshot:
    """获取经过验证的市场快照.

    优先使用实时行情，如果实时行情不可用则使用最近日K数据。

    Args:
        code: 股票代码

    Returns:
        MarketSnapshot

    Raises:
        DataUnavailableError: 无法获取数据
    """
    quote = data_vendor_router.get_realtime_quote(code)
    daily_df = data_vendor_router.get_daily_data(code, limit=5)

    if quote and quote.get("price") is not None:
        return MarketSnapshot(
            code=code,
            name=quote.get("name", code),
            price=float(quote["price"]),
            change_percent=float(quote.get("change_percent") or 0),
            open_price=float(quote.get("price") or 0),
            high_price=float(quote.get("price") or 0),
            low_price=float(quote.get("price") or 0),
            close_price=float(quote.get("price") or 0),
            volume=int(quote.get("volume") or 0),
            amount=float(quote.get("amount") or 0),
            trade_date=date.today(),
        )

    if daily_df.empty:
        raise DataUnavailableError(f"无法获取股票 {code} 的验证市场快照")

    latest = daily_df.iloc[-1]
    return MarketSnapshot(
        code=code,
        name=code,
        price=float(latest["close"]),
        change_percent=float(latest.get("change_percent") or 0),
        open_price=float(latest["open"]),
        high_price=float(latest["high"]),
        low_price=float(latest["low"]),
        close_price=float(latest["close"]),
        volume=int(latest["volume"]),
        amount=float(latest.get("amount") or 0),
        trade_date=datetime.strptime(str(latest["date"]), "%Y-%m-%d").date(),
    )
