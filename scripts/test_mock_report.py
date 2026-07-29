#!/usr/bin/env python3
"""
模拟晨报邮件测试
无需数据库，直接测试邮件模板渲染和发送
"""

import asyncio
import sys
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import List, Optional

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))

from backend.app.core.notifications.email_sender import EmailSender


@dataclass
class MockStockNews:
    """模拟新闻数据"""

    title: str
    content: str = ""
    source: str = "财经网"
    sentiment: str = "positive"


@dataclass
class MockStockReport:
    """模拟股票报告数据"""

    code: str
    name: str
    current_price: float
    change_percent: float
    ma_signal: str
    macd_signal: str
    kdj_signal: str
    rsi_signal: str
    ai_summary: str
    ai_suggestion: str
    risk_warning: str
    news: List[MockStockNews] = field(default_factory=list)


@dataclass
class MockDailyReport:
    """模拟每日晨报"""

    email: str
    date: date
    subject: str
    stocks: List[MockStockReport]
    html_content: str = ""
    text_content: str = ""


def generate_mock_report() -> MockDailyReport:
    """生成模拟晨报数据"""

    # 模拟股票数据
    stocks = [
        MockStockReport(
            code="600519",
            name="贵州茅台",
            current_price=1680.50,
            change_percent=2.35,
            ma_signal="多头排列",
            macd_signal="金叉",
            kdj_signal="超买",
            rsi_signal="强势",
            ai_summary="""技术面呈现多头排列，股价站稳MA5/MA10/MA20上方。
MACD指标出现金叉信号，动能转强。
成交量较昨日放大15%，资金流入明显。""",
            ai_suggestion="建议持仓观望，关注1700元整数关口压力位。",
            risk_warning="短期涨幅较大，注意回调风险。",
            news=[
                MockStockNews("贵州茅台上半年业绩稳健增长", sentiment="positive"),
                MockStockNews("白酒行业景气度持续回升", sentiment="positive"),
                MockStockNews("机构维持茅台买入评级", sentiment="positive"),
            ],
        ),
        MockStockReport(
            code="000001",
            name="平安银行",
            current_price=12.85,
            change_percent=-0.78,
            ma_signal="震荡整理",
            macd_signal="粘合",
            kdj_signal="中性",
            rsi_signal="中性",
            ai_summary="""股价在MA20附近震荡整理，多空双方力量均衡。
MACD指标粘合，等待方向选择。
近期成交量萎缩，市场观望情绪浓厚。""",
            ai_suggestion="建议轻仓观望，等待突破方向确认。",
            risk_warning="银行板块整体承压，注意系统性风险。",
            news=[
                MockStockNews("银行业净息差持续收窄", sentiment="negative"),
                MockStockNews("平安银行数字化转型加速", sentiment="positive"),
            ],
        ),
    ]

    return MockDailyReport(
        email="iszhaotz@163.com",
        date=date.today(),
        subject=f"【股票晨报】{date.today().strftime('%Y年%m月%d日')} 早盘分析",
        stocks=stocks,
    )


def render_html_report(report: MockDailyReport) -> str:
    """渲染HTML晨报"""

    stocks_html = ""
    for stock in report.stocks:
        change_color = "#e74c3c" if stock.change_percent > 0 else "#27ae60"
        change_sign = "+" if stock.change_percent > 0 else ""

        news_html = ""
        for news in stock.news:
            emoji = (
                "🟢"
                if news.sentiment == "positive"
                else "🔴"
                if news.sentiment == "negative"
                else "⚪"
            )
            news_html += f"<li>{emoji} {news.title}</li>"

        stocks_html += f"""
        <div style="border: 1px solid #e0e0e0; border-radius: 8px; padding: 15px; margin-bottom: 15px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                <h3 style="margin: 0; color: #2c3e50;">{stock.name} ({stock.code})</h3>
                <div style="text-align: right;">
                    <div style="font-size: 20px; font-weight: bold; color: {change_color};">
                        ¥{stock.current_price:.2f}
                    </div>
                    <div style="color: {change_color}; font-size: 14px;">
                        {change_sign}{stock.change_percent:.2f}%
                    </div>
                </div>
            </div>

            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 10px 0; padding: 10px; background: #f8f9fa; border-radius: 4px;">
                <div style="text-align: center;">
                    <div style="font-size: 11px; color: #7f8c8d;">MA</div>
                    <div style="font-size: 12px; font-weight: bold;">{stock.ma_signal}</div>
                </div>
                <div style="text-align: center;">
                    <div style="font-size: 11px; color: #7f8c8d;">MACD</div>
                    <div style="font-size: 12px; font-weight: bold;">{stock.macd_signal}</div>
                </div>
                <div style="text-align: center;">
                    <div style="font-size: 11px; color: #7f8c8d;">KDJ</div>
                    <div style="font-size: 12px; font-weight: bold;">{stock.kdj_signal}</div>
                </div>
                <div style="text-align: center;">
                    <div style="font-size: 11px; color: #7f8c8d;">RSI</div>
                    <div style="font-size: 12px; font-weight: bold;">{stock.rsi_signal}</div>
                </div>
            </div>

            <div style="margin: 10px 0;">
                <h4 style="margin: 0 0 5px 0; color: #34495e; font-size: 14px;">📊 AI分析</h4>
                <p style="margin: 0; color: #555; line-height: 1.6; white-space: pre-line;">{stock.ai_summary}</p>
            </div>

            <div style="background: #e8f4f8; padding: 10px; border-radius: 4px; margin: 10px 0;">
                <strong>💡 建议：</strong>{stock.ai_suggestion}
            </div>

            <div style="background: #fff3cd; padding: 10px; border-radius: 4px; margin: 10px 0;">
                <strong>⚠️ 风险提示：</strong>{stock.risk_warning}
            </div>

            <div style="margin-top: 10px;">
                <h4 style="margin: 0 0 5px 0; color: #34495e; font-size: 14px;">📰 相关资讯</h4>
                <ul style="margin: 0; padding-left: 20px; color: #555;">{news_html}</ul>
            </div>
        </div>
        """

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>股票晨报</title>
    </head>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f5f5; margin: 0; padding: 20px;">
        <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center;">
                <h1 style="margin: 0; font-size: 24px;">📈 股票晨报</h1>
                <p style="margin: 5px 0 0 0; opacity: 0.9;">{report.date.strftime('%Y年%m月%d日')}</p>
            </div>

            <div style="padding: 20px;">
                <p style="color: #666; margin: 0 0 15px 0;">
                    尊敬的投资者，早上好！以下是您关注股票的早盘分析报告：
                </p>

                {stocks_html}

                <div style="border-top: 1px solid #e0e0e0; padding-top: 15px; margin-top: 20px; font-size: 12px; color: #999; text-align: center;">
                    <p>本报告仅供参考，不构成投资建议。股市有风险，投资需谨慎。</p>
                    <p>股票数据分析平台 © 2026</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """


def render_text_report(report: MockDailyReport) -> str:
    """渲染纯文本晨报"""

    text = f"""📈 股票晨报 - {report.date.strftime('%Y年%m月%d日')}
{'=' * 50}

尊敬的投资者，早上好！以下是您关注股票的早盘分析报告：

"""

    for stock in report.stocks:
        change_sign = "+" if stock.change_percent > 0 else ""
        text += f"""
【{stock.name} ({stock.code})】
当前价格: ¥{stock.current_price:.2f} ({change_sign}{stock.change_percent:.2f}%)

技术指标:
  - MA: {stock.ma_signal}
  - MACD: {stock.macd_signal}
  - KDJ: {stock.kdj_signal}
  - RSI: {stock.rsi_signal}

AI分析:
{stock.ai_summary}

💡 建议: {stock.ai_suggestion}

⚠️ 风险提示: {stock.risk_warning}

📰 相关资讯:
"""
        for news in stock.news:
            text += f"  - {news.title}\n"
        text += "\n" + "-" * 40 + "\n"

    text += """
本报告仅供参考，不构成投资建议。股市有风险，投资需谨慎。

股票数据分析平台 © 2026
"""
    return text


async def send_mock_report():
    """发送模拟晨报"""
    print("=" * 50)
    print("📧 模拟晨报邮件测试")
    print("=" * 50)

    # 生成模拟数据
    report = generate_mock_report()
    print(f"\n📊 生成晨报数据:")
    print(f"   日期: {report.date}")
    print(f"   股票数: {len(report.stocks)}")
    for stock in report.stocks:
        print(f"   - {stock.name} ({stock.code}): ¥{stock.current_price}")

    # 渲染邮件内容
    print("\n📝 渲染邮件模板...")
    html_content = render_html_report(report)
    text_content = render_text_report(report)
    print(f"   HTML长度: {len(html_content)} 字符")
    print(f"   文本长度: {len(text_content)} 字符")

    # 发送邮件
    print(f"\n📮 发送邮件到: {report.email}")
    sender = EmailSender()

    success = await sender.send_email(
        to_email=report.email,
        subject=report.subject,
        html_content=html_content,
        text_content=text_content,
    )

    if success:
        print("\n✅ 晨报邮件发送成功！")
        print(f"   请检查 {report.email} 收件箱")
    else:
        print("\n❌ 晨报邮件发送失败")

    return success


if __name__ == "__main__":
    try:
        success = asyncio.run(send_mock_report())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n测试被中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n测试异常: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
