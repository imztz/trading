"""邮件渲染回归测试."""

from datetime import date

import pytest
from app.core.notifications.news_fetcher import NewsItem
from app.core.notifications.report_generator import StockReport
from jinja2 import Environment, FileSystemLoader


class TestEmailRendering:
    """测试邮件模板渲染."""

    @pytest.fixture
    def stock_report(self) -> StockReport:
        """创建测试报告数据."""
        return StockReport(
            code="000001",
            name="平安银行",
            yesterday={
                "date": date(2026, 7, 27),
                "open": 10.0,
                "close": 10.5,
                "high": 10.6,
                "low": 9.9,
                "volume": 1000000,
                "amount": 10500000.0,
                "change_percent": 1.2,
            },
            indicators={
                "macd": {"signal": "golden_cross", "signal_text": "金叉", "signal_type": "buy"},
                "kdj": {
                    "k": 30.0,
                    "d": 25.0,
                    "signal": "golden_cross",
                    "signal_text": "K>D",
                    "signal_type": "buy",
                },
                "rsi": {
                    "rsi6": 55.0,
                    "signal": "strong",
                    "signal_text": "强势",
                    "signal_type": "buy",
                },
            },
            ai_summary="技术面偏多",
            ai_suggestion="关注",
            ai_risk="注意回调",
            key_levels={"support": 10.0, "resistance": 11.0},
            news=[NewsItem(title="测试新闻", source="测试")],
            today_open={"open": 10.5, "current": 10.6, "change": 1.5},
            open_price=10.0,
            close_price=10.5,
            high_price=10.6,
            low_price=9.9,
            change_percent=1.2,
            volume=1000000,
            amount=10500000.0,
            ai_analysis={
                "summary": "技术面偏多",
                "suggestion": "关注",
                "risk_warning": "注意回调",
                "key_levels": {"support": 10.0, "resistance": 11.0},
            },
        )

    def test_html_template_rendering(self, stock_report: StockReport) -> None:
        """测试 HTML 模板能正确渲染."""
        env = Environment(
            loader=FileSystemLoader("backend/app/core/notifications/templates"),
            autoescape=True,
        )
        template = env.get_template("daily_report.html")
        html = template.render(
            report_date="2026年07月28日",
            weekday="周一",
            stocks=[stock_report],
        )
        assert "平安银行" in html
        assert "10.50" in html
        assert "AI分析" in html
        assert "测试新闻" in html
