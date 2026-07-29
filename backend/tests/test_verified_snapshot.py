"""验证市场快照测试."""
from datetime import date
from typing import Any

import pandas as pd
import pytest
from app.core.data.verified_snapshot import MarketSnapshot, get_verified_market_snapshot


class TestMarketSnapshot:
    """测试 MarketSnapshot."""

    def test_creation(self) -> None:
        snapshot = MarketSnapshot(
            code="000001",
            name="平安银行",
            price=10.5,
            change_percent=1.2,
            open_price=10.3,
            high_price=10.6,
            low_price=10.2,
            close_price=10.5,
            volume=1000000,
            amount=10500000.0,
            trade_date=date(2026, 7, 28),
        )
        assert snapshot.code == "000001"
        assert snapshot.price == 10.5


class TestGetVerifiedMarketSnapshot:
    """测试 get_verified_market_snapshot."""

    def test_mock_data_source(self, monkeypatch: pytest.MonkeyPatch) -> None:
        def mock_realtime_quote(code: str) -> dict[str, Any]:
            return {
                "code": code,
                "name": "测试股票",
                "price": 10.0,
                "change_percent": 0.5,
                "volume": 1000,
                "amount": 10000.0,
            }

        def mock_daily_data(code: str, limit: int = 365) -> pd.DataFrame:
            return pd.DataFrame(
                {
                    "date": ["2026-07-28"],
                    "open": [9.8],
                    "close": [10.0],
                    "high": [10.2],
                    "low": [9.7],
                    "volume": [1000],
                    "amount": [10000.0],
                }
            )

        from app.core.data import interface

        monkeypatch.setattr(interface.data_vendor_router, "get_realtime_quote", mock_realtime_quote)
        monkeypatch.setattr(interface.data_vendor_router, "get_daily_data", mock_daily_data)

        snapshot = get_verified_market_snapshot("000001")
        assert snapshot.code == "000001"
        assert snapshot.price == 10.0
