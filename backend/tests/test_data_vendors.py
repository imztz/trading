"""数据供应商测试."""

import pytest
from app.core.data.interface import DataVendorRouter
from app.core.data.vendors.mock_vendor import MockVendor


class TestMockVendor:
    """测试 Mock 供应商."""

    def test_get_stock_list(self) -> None:
        vendor = MockVendor()
        df = vendor.get_stock_list()
        assert not df.empty
        assert "code" in df.columns

    def test_get_daily_data(self) -> None:
        vendor = MockVendor()
        df = vendor.get_daily_data("000001")
        assert not df.empty
        assert "open" in df.columns
        assert "close" in df.columns

    def test_get_realtime_quote(self) -> None:
        vendor = MockVendor()
        quote = vendor.get_realtime_quote("000001")
        assert quote is not None
        assert quote["code"] == "000001"

    def test_get_fundamentals(self) -> None:
        vendor = MockVendor()
        data = vendor.get_fundamentals("000001")
        assert "pe_ttm" in data
        assert "pb" in data


class TestDataVendorRouter:
    """测试供应商路由."""

    def test_mock_only_router(self) -> None:
        router = DataVendorRouter(["mock"])
        df = router.get_stock_list()
        assert not df.empty

    def test_fallback_to_mock(self) -> None:
        router = DataVendorRouter(["unknown", "mock"])
        df = router.get_stock_list()
        assert not df.empty

    def test_no_vendor_available(self) -> None:
        with pytest.raises(Exception):
            DataVendorRouter(["unknown"])
