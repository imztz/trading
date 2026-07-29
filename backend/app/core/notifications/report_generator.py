"""
晨报生成器
整合股票数据、技术指标、AI分析和新闻，生成每日晨报
"""

import logging
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional

import jinja2
from app.core.ai.analysis_generator import ai_generator
from app.core.data.akshare_client import akshare_client
from app.core.notifications.news_fetcher import NewsFetcher, NewsItem
from app.models.stock import Stock, StockDailyData, StockIndicator
from app.models.subscription import Subscription
from app.models.user import User, UserEmailSetting
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


def _decimal_to_float(value: Optional[Decimal]) -> Optional[float]:
    """将 Decimal 数值显式转换为 float"""
    return float(value) if value is not None else None


def _value_or_neutral(value: Optional[str]) -> str:
    """将可选信号值转换为非 None 字符串"""
    return value or "neutral"


@dataclass
class StockReport:
    """单只股票报告数据"""

    code: str
    name: str
    yesterday: Dict[str, Any]  # 昨日行情
    indicators: Dict[str, Any]  # 技术指标
    ai_summary: str
    ai_suggestion: str
    ai_risk: str
    key_levels: Dict[str, Any]
    news: List[NewsItem]
    today_open: Optional[Dict[str, Any]] = None
    # 模板渲染兼容字段
    open_price: Optional[float] = None
    close_price: Optional[float] = None
    high_price: Optional[float] = None
    low_price: Optional[float] = None
    change_percent: Optional[float] = None
    volume: Optional[int] = None
    amount: Optional[float] = None
    ai_analysis: Optional[Dict[str, Any]] = None


@dataclass
class DailyReport:
    """每日晨报"""

    user_id: int
    email: str
    report_date: date
    subject: str
    html_content: str
    text_content: str
    stocks: List[StockReport]


class ReportGenerator:
    """晨报生成器"""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.news_fetcher = NewsFetcher()
        self.template_env = self._init_templates()

    def _init_templates(self) -> jinja2.Environment:
        """初始化模板环境"""
        template_loader = jinja2.FileSystemLoader(
            searchpath="backend/app/core/notifications/templates"
        )
        return jinja2.Environment(
            loader=template_loader, autoescape=jinja2.select_autoescape(["html", "xml"])
        )

    async def generate_daily_report(self, user_id: int) -> Optional[DailyReport]:
        """
        生成用户每日晨报

        Args:
            user_id: 用户ID

        Returns:
            DailyReport 或 None
        """
        logger.info(f"开始生成用户 {user_id} 的晨报")

        # 1. 获取用户信息
        user_result = await self.db.execute(select(User).where(User.id == user_id))
        user = user_result.scalar_one_or_none()
        if not user:
            logger.error(f"用户不存在: {user_id}")
            return None

        # 2. 获取邮箱设置
        email_setting_result = await self.db.execute(
            select(UserEmailSetting).where(UserEmailSetting.user_id == user_id)
        )
        email_setting = email_setting_result.scalar_one_or_none()
        if not email_setting or not email_setting.email_enabled:
            logger.warning(f"用户 {user_id} 未启用邮件推送")
            return None

        # 3. 获取订阅列表
        subscription_result = await self.db.execute(
            select(Subscription)
            .where(Subscription.user_id == user_id)
            .where(Subscription.push_enabled.is_(True))
        )
        subscriptions = subscription_result.scalars().all()

        if not subscriptions:
            logger.info(f"用户 {user_id} 没有启用的订阅")
            return None

        # 4. 为每只股票生成报告
        stock_reports: list[StockReport] = []
        for sub in subscriptions:
            try:
                stock_report = await self._generate_stock_report(sub.stock_code)
                if stock_report:
                    stock_reports.append(stock_report)
            except Exception as e:
                logger.error(f"生成股票 {sub.stock_code} 报告失败: {e}")
                continue

        if not stock_reports:
            logger.warning(f"没有成功生成任何股票报告: {user_id}")
            return None

        # 5. 渲染模板
        report_date = date.today()
        html_content = self._render_html_template(report_date, stock_reports)
        text_content = self._render_text_template(report_date, stock_reports)

        report = DailyReport(
            user_id=user_id,
            email=email_setting.email,
            report_date=report_date,
            subject=f"【股票晨报】{report_date.strftime('%m月%d日')} 关注股票行情速递",
            html_content=html_content,
            text_content=text_content,
            stocks=stock_reports,
        )

        logger.info(f"晨报生成完成: {user_id}, 包含 {len(stock_reports)} 只股票")
        return report

    async def _generate_stock_report(self, code: str) -> Optional[StockReport]:
        """
        生成单只股票报告

        Args:
            code: 股票代码

        Returns:
            StockReport 或 None
        """
        # 1. 获取股票信息
        stock_result = await self.db.execute(select(Stock).where(Stock.code == code))
        stock = stock_result.scalar_one_or_none()
        if not stock:
            logger.error(f"股票不存在: {code}")
            return None

        # 2. 获取昨日行情
        yesterday_data_result = await self.db.execute(
            select(StockDailyData)
            .where(StockDailyData.stock_code == code)
            .order_by(StockDailyData.trade_date.desc())
        )
        yesterday_data = yesterday_data_result.scalars().first()

        if not yesterday_data:
            logger.warning(f"股票 {code} 无历史数据")
            return None

        yesterday: dict[str, Any] = {
            "date": yesterday_data.trade_date,
            "open": _decimal_to_float(yesterday_data.open_price),
            "high": _decimal_to_float(yesterday_data.high_price),
            "low": _decimal_to_float(yesterday_data.low_price),
            "close": _decimal_to_float(yesterday_data.close_price),
            "volume": yesterday_data.volume,
            "amount": _decimal_to_float(yesterday_data.amount),
            "change_percent": _decimal_to_float(yesterday_data.change_percent),
        }

        # 3. 获取技术指标
        indicator_result = await self.db.execute(
            select(StockIndicator)
            .where(StockIndicator.stock_code == code)
            .order_by(StockIndicator.trade_date.desc())
        )
        indicator = indicator_result.scalar_one_or_none()

        indicators = {}
        if indicator:
            indicators = {
                "macd": {
                    "signal": indicator.macd_signal or "neutral",
                    "signal_text": self._get_macd_text(indicator.macd_signal),
                    "signal_type": self._get_signal_type(indicator.macd_signal),
                },
                "kdj": {
                    "k": indicator.kdj_k,
                    "d": indicator.kdj_d,
                    "signal": indicator.kdj_signal or "neutral",
                    "signal_text": self._get_kdj_text(indicator.kdj_signal),
                    "signal_type": self._get_signal_type(indicator.kdj_signal),
                },
                "rsi": {
                    "rsi6": indicator.rsi6,
                    "signal": indicator.rsi_signal or "neutral",
                    "signal_text": self._get_rsi_text(indicator.rsi_signal),
                    "signal_type": self._get_signal_type(indicator.rsi_signal),
                },
            }

        # 4. 获取新闻
        news = await self.news_fetcher.get_stock_news(code, limit=5)

        # 5. 生成AI分析
        try:
            from app.core.analysis.indicators import (
                BOLLData,
                IndicatorResult,
                KDJData,
                MACDData,
                MAData,
                RSIData,
            )

            # 构建指标对象
            indicator_obj = IndicatorResult(
                ma=MAData(
                    ma5=_decimal_to_float(indicator.ma5) if indicator else None,
                    ma10=_decimal_to_float(indicator.ma10) if indicator else None,
                    ma20=_decimal_to_float(indicator.ma20) if indicator else None,
                ),
                macd=MACDData(
                    signal=_value_or_neutral(indicator.macd_signal) if indicator else "neutral"
                ),
                kdj=KDJData(
                    k=_decimal_to_float(indicator.kdj_k) if indicator else None,
                    d=_decimal_to_float(indicator.kdj_d) if indicator else None,
                    signal=_value_or_neutral(indicator.kdj_signal) if indicator else "neutral",
                ),
                rsi=RSIData(
                    rsi6=_decimal_to_float(indicator.rsi6) if indicator else None,
                    signal=_value_or_neutral(indicator.rsi_signal) if indicator else "neutral",
                ),
                boll=BOLLData(position="middle"),
            )

            yesterday_close: float = float(yesterday.get("close") or 0)
            yesterday_change: float = float(yesterday.get("change_percent") or 0)

            trend_data: dict[str, Any] = {
                "short_term": "UP" if yesterday_change > 0 else "DOWN",
                "medium_term": "CONSOLIDATION",
                "strength": 50,
                "support_levels": [],
                "resistance_levels": [],
            }

            ai_result: dict[str, Any] = await ai_generator.generate_analysis(
                stock_code=code,
                stock_name=stock.name,
                current_price=yesterday_close,
                change_percent=yesterday_change,
                indicators=indicator_obj,
                trend_data=trend_data,
            )

            ai_summary = str(ai_result.get("summary", "暂无分析"))
            ai_suggestion = str(ai_result.get("suggestion", "观望"))
            ai_risk = str(ai_result.get("risk_warning", "注意风险"))
            key_levels = ai_result.get("key_levels", {})

        except Exception as e:
            logger.error(f"AI分析生成失败 {code}: {e}")
            ai_summary = "AI分析暂时不可用"
            ai_suggestion = "观望"
            ai_risk = "请自行判断风险"
            key_levels = {}

        # 6. 获取今日开盘（如果有实时数据）
        today_open = None
        try:
            quote = akshare_client.get_realtime_quote(code)
            if quote and quote.get("price"):
                today_open = {
                    "open": quote.get("price"),
                    "current": quote.get("price"),
                    "change": quote.get("change_percent", 0),
                }
        except Exception as e:
            logger.debug(f"获取实时行情失败 {code}: {e}")

        return StockReport(
            code=code,
            name=stock.name,
            yesterday=yesterday,
            indicators=indicators,
            ai_summary=ai_summary,
            ai_suggestion=ai_suggestion,
            ai_risk=ai_risk,
            key_levels=key_levels,
            news=news,
            today_open=today_open,
            open_price=float(yesterday.get("open") or 0),
            close_price=float(yesterday.get("close") or 0),
            high_price=float(yesterday.get("high") or 0),
            low_price=float(yesterday.get("low") or 0),
            change_percent=float(yesterday.get("change_percent") or 0),
            volume=int(yesterday.get("volume") or 0),
            amount=float(yesterday.get("amount") or 0),
            ai_analysis={
                "summary": ai_summary,
                "suggestion": ai_suggestion,
                "risk_warning": ai_risk,
                "key_levels": key_levels,
            },
        )

    def _render_html_template(self, report_date: date, stocks: List[StockReport]) -> str:
        """渲染 HTML 模板"""
        try:
            template = self.template_env.get_template("daily_report.html")
            return template.render(
                report_date=report_date.strftime("%Y年%m月%d日"),
                weekday=self._get_weekday(report_date),
                stocks=stocks,
            )
        except Exception as e:
            logger.error(f"HTML模板渲染失败: {e}")
            # 返回简单的备用模板
            return self._render_fallback_html(report_date, stocks)

    def _render_text_template(self, report_date: date, stocks: List[StockReport]) -> str:
        """渲染纯文本模板"""
        try:
            template = self.template_env.get_template("daily_report.txt")
            return template.render(
                report_date=report_date.strftime("%Y年%m月%d日"),
                weekday=self._get_weekday(report_date),
                stocks=stocks,
            )
        except Exception as e:
            logger.error(f"文本模板渲染失败: {e}")
            return self._render_fallback_text(report_date, stocks)

    def _render_fallback_html(self, report_date: date, stocks: List[StockReport]) -> str:
        """备用 HTML 模板"""
        html = f"""
        <h1>股票晨报 - {report_date}</h1>
        <p>您关注的 {len(stocks)} 只股票:</p>
        """
        for stock in stocks:
            html += f"""
            <h2>{stock.name} ({stock.code})</h2>
            <p>昨日收盘: {stock.yesterday.get('close')}</p>
            <p>AI建议: {stock.ai_suggestion}</p>
            <hr>
            """
        return html

    def _render_fallback_text(self, report_date: date, stocks: List[StockReport]) -> str:
        """备用文本模板"""
        text = f"股票晨报 - {report_date}\n\n"
        for stock in stocks:
            text += f"{stock.name} ({stock.code})\n"
            text += f"昨日收盘: {stock.yesterday.get('close')}\n"
            text += f"AI建议: {stock.ai_suggestion}\n\n"
        return text

    @staticmethod
    def _get_weekday(d: date) -> str:
        """获取星期几"""
        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        return weekdays[d.weekday()]

    @staticmethod
    def _get_macd_text(signal: Optional[str]) -> str:
        """获取 MACD 信号文本"""
        texts = {
            "golden_cross": "金叉",
            "death_cross": "死叉",
            "above": "DIF>DEA",
            "below": "DIF<DEA",
        }
        return texts.get(signal or "", "中性")

    @staticmethod
    def _get_kdj_text(signal: Optional[str]) -> str:
        """获取 KDJ 信号文本"""
        texts = {
            "overbought": "超买",
            "oversold": "超卖",
            "golden_cross": "K>D",
            "death_cross": "K<D",
        }
        return texts.get(signal or "", "中性")

    @staticmethod
    def _get_rsi_text(signal: Optional[str]) -> str:
        """获取 RSI 信号文本"""
        texts = {
            "overbought": "超买",
            "oversold": "超卖",
            "strong": "强势",
            "weak": "弱势",
        }
        return texts.get(signal or "", "中性")

    @staticmethod
    def _get_signal_type(signal: Optional[str]) -> str:
        """获取信号类型（用于前端样式）"""
        buy_signals = ["golden_cross", "oversold", "above", "strong"]
        sell_signals = ["death_cross", "overbought", "below", "weak"]
        if signal in buy_signals:
            return "buy"
        elif signal in sell_signals:
            return "sell"
        return "neutral"
