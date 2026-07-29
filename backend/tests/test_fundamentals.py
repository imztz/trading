"""基本面指标计算测试."""

from app.core.analysis.fundamentals import FundamentalAnalyzer


class TestFundamentalAnalyzer:
    """测试基本面分析器."""

    def test_healthy_stock(self) -> None:
        fundamentals = {
            "code": "000001",
            "name": "平安银行",
            "pe_ttm": 12.0,
            "pb": 1.2,
            "roe": 18.0,
            "debt_ratio": 50.0,
            "revenue_growth": 10.0,
            "profit_growth": 15.0,
        }
        result = FundamentalAnalyzer.analyze(fundamentals)
        assert result.score > 50
        assert result.pe_ttm == 12.0

    def test_loss_making_stock(self) -> None:
        fundamentals = {
            "code": "000002",
            "name": "亏损公司",
            "pe_ttm": -5.0,
            "pb": 0.8,
            "roe": 2.0,
            "debt_ratio": 80.0,
            "revenue_growth": -30.0,
            "profit_growth": -40.0,
        }
        result = FundamentalAnalyzer.analyze(fundamentals)
        assert result.score < 50
        assert result.risk_flags is not None
        assert any("市盈率为负" in flag for flag in result.risk_flags)

    def test_overvalued_stock(self) -> None:
        fundamentals = {
            "code": "000003",
            "name": "高估值公司",
            "pe_ttm": 60.0,
            "pb": 6.0,
            "roe": 10.0,
        }
        result = FundamentalAnalyzer.analyze(fundamentals)
        assert result.score < 60
