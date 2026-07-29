#!/usr/bin/env python3
"""
股票技术分析报告生成与发送
分析指定股票并发送技术报告到邮箱
"""

import asyncio
import sys
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import akshare as ak
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import settings
from backend.app.core.analysis.indicators import IndicatorCalculator
from backend.app.core.notifications.email_sender import EmailConfig, EmailSender
from backend.app.core.notifications.report_generator import ReportGenerator
from backend.app.db.connection import AsyncSessionLocal

# 分析的股票列表
STOCKS_TO_ANALYZE = [
    {"code": "300763", "name": "锦浪科技"},
    {"code": "002384", "name": "东山精密"},
]


def fetch_stock_data(stock_code: str, days: int = 60) -> pd.DataFrame:
    """获取股票历史数据"""
    try:
        df = ak.stock_zh_a_hist(
            symbol=stock_code,
            period="daily",
            start_date=(datetime.now() - pd.Timedelta(days=days)).strftime("%Y%m%d"),
            end_date=datetime.now().strftime("%Y%m%d"),
            adjust="qfq",
        )
        if df is not None and not df.empty:
            df.columns = [
                "date",
                "open",
                "close",
                "high",
                "low",
                "volume",
                "amount",
                "amplitude",
                "pct_change",
                "change_amount",
                "turnover",
            ]
        return df
    except Exception as e:
        print(f"获取股票 {stock_code} 数据失败: {e}")
        return pd.DataFrame()


def fetch_stock_spot(stock_code: str) -> dict:
    """获取股票实时行情"""
    try:
        df = ak.stock_zh_a_spot_em()
        stock_row = df[df["代码"] == stock_code]
        if not stock_row.empty:
            row = stock_row.iloc[0]
            return {
                "name": row["名称"],
                "price": float(row["最新价"]) if pd.notna(row["最新价"]) else 0,
                "change_pct": float(row["涨跌幅"]) if pd.notna(row["涨跌幅"]) else 0,
                "volume": float(row["成交量"]) if pd.notna(row["成交量"]) else 0,
                "turnover": float(row["成交额"]) if pd.notna(row["成交额"]) else 0,
                "high": float(row["最高"]) if pd.notna(row["最高"]) else 0,
                "low": float(row["最低"]) if pd.notna(row["最低"]) else 0,
            }
    except Exception as e:
        print(f"获取实时行情失败: {e}")
    return {}


def analyze_technical(stock_code: str, stock_name: str, df: pd.DataFrame) -> dict:
    """技术分析"""
    if df.empty or len(df) < 20:
        return {"error": "数据不足"}

    # 重命名列以匹配指标计算器
    df_analysis = df.rename(
        columns={"open": "open", "high": "high", "low": "low", "close": "close", "volume": "volume"}
    )

    # 计算技术指标
    indicators = IndicatorCalculator.calculate_all(df_analysis)
    trend = IndicatorCalculator.calculate_trend(df_analysis, indicators)

    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else latest

    # 价格分析
    price_change = latest["close"] - prev["close"]
    price_change_pct = (price_change / prev["close"]) * 100 if prev["close"] != 0 else 0

    # 成交量分析
    volume_avg = df["volume"].tail(20).mean()
    volume_ratio = latest["volume"] / volume_avg if volume_avg > 0 else 0

    return {
        "stock_code": stock_code,
        "stock_name": stock_name,
        "current_price": round(latest["close"], 2),
        "price_change": round(price_change, 2),
        "price_change_pct": round(price_change_pct, 2),
        "volume": int(latest["volume"]),
        "volume_ratio": round(volume_ratio, 2),
        "turnover_rate": round(latest.get("turnover", 0), 2),
        "ma5": round(indicators.ma.ma5, 2) if indicators.ma else None,
        "ma20": round(indicators.ma.ma20, 2) if indicators.ma else None,
        "macd_signal": indicators.macd.signal if indicators.macd else "neutral",
        "kdj_signal": indicators.kdj.signal if indicators.kdj else "neutral",
        "rsi6": round(indicators.rsi.rsi6, 2) if indicators.rsi else None,
        "trend": trend,
        "high_20": round(df["high"].tail(20).max(), 2),
        "low_20": round(df["low"].tail(20).min(), 2),
    }


def analyze_capital_flow(stock_code: str) -> dict:
    """资金流向分析（简化版）"""
    try:
        df = ak.stock_individual_fund_flow(
            stock=stock_code, market="sz" if stock_code.startswith("3") else "sh"
        )
        if not df.empty:
            latest = df.iloc[0]
            return {
                "main_net": float(latest.get("主力净流入", 0)),
                "retail_net": float(latest.get("散户净流入", 0)),
                "large_net": float(latest.get("大单净流入", 0)),
                "medium_net": float(latest.get("中单净流入", 0)),
                "small_net": float(latest.get("小单净流入", 0)),
            }
    except Exception as e:
        print(f"获取资金流向失败: {e}")
    return {}


def generate_report_html(analyses: list) -> str:
    """生成HTML格式的技术报告"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
            .container { max-width: 800px; margin: 0 auto; padding: 20px; }
            h1 { color: #1a5276; border-bottom: 2px solid #1a5276; padding-bottom: 10px; }
            h2 { color: #2874a6; margin-top: 30px; }
            .stock-card { background: #f8f9fa; border-left: 4px solid #2874a6; padding: 15px; margin: 20px 0; }
            .price { font-size: 24px; font-weight: bold; color: #e74c3c; }
            .price-down { color: #27ae60; }
            .indicator { display: inline-block; margin: 5px 10px; padding: 5px 10px; background: #e8f4f8; border-radius: 4px; }
            .signal-buy { color: #e74c3c; font-weight: bold; }
            .signal-sell { color: #27ae60; font-weight: bold; }
            table { width: 100%; border-collapse: collapse; margin: 15px 0; }
            th, td { padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background: #2874a6; color: white; }
            .footer { margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📊 股票技术分析报告</h1>
            <p>报告生成时间: {report_time}</p>
    """.format(
        report_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    for analysis in analyses:
        if "error" in analysis:
            continue

        price_class = "price-down" if analysis["price_change"] < 0 else "price"
        trend_signal = analysis["trend"].get("short_term", "unknown")

        html += f"""
            <div class="stock-card">
                <h2>{analysis['stock_name']} ({analysis['stock_code']})</h2>
                <div class="{price_class}">
                    ¥{analysis['current_price']}
                    <span>({analysis['price_change']:+.2f} / {analysis['price_change_pct']:+.2f}%)</span>
                </div>

                <h3>📈 技术指标</h3>
                <div>
                    <span class="indicator">MA5: {analysis.get('ma5', '-')}</span>
                    <span class="indicator">MA20: {analysis.get('ma20', '-')}</span>
                    <span class="indicator">RSI6: {analysis.get('rsi6', '-')}</span>
                    <span class="indicator">换手率: {analysis.get('turnover_rate', '-'):.2f}%</span>
                </div>

                <h3>📊 信号分析</h3>
                <table>
                    <tr><th>指标</th><th>信号</th><th>说明</th></tr>
                    <tr>
                        <td>短期趋势</td>
                        <td class="{'signal-buy' if trend_signal == 'UP' else 'signal-sell' if trend_signal == 'DOWN' else ''}">{trend_signal}</td>
                        <td>基于均线系统</td>
                    </tr>
                    <tr>
                        <td>MACD</td>
                        <td>{analysis.get('macd_signal', '-')}</td>
                        <td>趋势动能指标</td>
                    </tr>
                    <tr>
                        <td>KDJ</td>
                        <td>{analysis.get('kdj_signal', '-')}</td>
                        <td>超买超卖指标</td>
                    </tr>
                </table>

                <h3>💰 资金流向</h3>
                <p>主力净流入: {analysis.get('capital_flow', {}).get('main_net', 0):,.0f} 万元</p>
                <p>散户净流入: {analysis.get('capital_flow', {}).get('retail_net', 0):,.0f} 万元</p>

                <h3>📉 支撑压力</h3>
                <p>20日最高: ¥{analysis.get('high_20', '-')} | 20日最低: ¥{analysis.get('low_20', '-')}</p>
            </div>
        """

    html += """
            <div class="footer">
                <p>⚠️ 免责声明：本报告仅供参考，不构成投资建议。股市有风险，投资需谨慎。</p>
                <p>Generated by 股票数据分析平台</p>
            </div>
        </div>
    </body>
    </html>
    """
    return html


def generate_report_text(analyses: list) -> str:
    """生成纯文本格式的技术报告"""
    text = "股票技术分析报告\n"
    text += "=" * 60 + "\n"
    text += f"报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

    for analysis in analyses:
        if "error" in analysis:
            continue

        text += f"\n【{analysis['stock_name']} ({analysis['stock_code']})】\n"
        text += "-" * 60 + "\n"
        text += f"当前价格: ¥{analysis['current_price']} ({analysis['price_change']:+.2f} / {analysis['price_change_pct']:+.2f}%)\n"
        text += f"技术指标: MA5={analysis.get('ma5', '-')}, MA20={analysis.get('ma20', '-')}, RSI6={analysis.get('rsi6', '-')}\n"
        text += (
            f"信号: MACD={analysis.get('macd_signal', '-')}, KDJ={analysis.get('kdj_signal', '-')}\n"
        )
        text += f"趋势: {analysis['trend'].get('short_term', '-')}\n"

        capital = analysis.get("capital_flow", {})
        if capital:
            text += f"资金流向: 主力净流入={capital.get('main_net', 0):,.0f}万元\n"

        text += f"20日区间: ¥{analysis.get('low_20', '-')} - ¥{analysis.get('high_20', '-')}\n"

    text += "\n" + "=" * 60 + "\n"
    text += "免责声明：本报告仅供参考，不构成投资建议。股市有风险，投资需谨慎。\n"
    return text


async def send_report_email(html_content: str, text_content: str, to_email: str):
    """发送报告邮件"""
    try:
        config = EmailConfig(
            smtp_host=settings.SMTP_HOST,
            smtp_port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            use_tls=True,
        )

        sender = EmailSender(config)

        subject = f"📊 股票技术分析报告 - {datetime.now().strftime('%Y-%m-%d')}"

        success = await sender.send_with_retry(
            to_email=to_email,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
            max_retries=3,
        )

        return success
    except Exception as e:
        print(f"发送邮件失败: {e}")
        return False


async def main():
    """主函数"""
    print("=" * 70)
    print("📊 股票技术分析报告生成")
    print("=" * 70)

    analyses = []

    # 分析每只股票
    for stock in STOCKS_TO_ANALYZE:
        print(f"\n🔍 正在分析 {stock['name']} ({stock['code']})...")

        # 获取历史数据
        df = fetch_stock_data(stock["code"])
        if df.empty:
            print(f"  ❌ 获取数据失败")
            continue

        # 技术分析
        analysis = analyze_technical(stock["code"], stock["name"], df)

        # 资金流向
        capital_flow = analyze_capital_flow(stock["code"])
        analysis["capital_flow"] = capital_flow

        analyses.append(analysis)
        print(f"  ✅ 分析完成")
        print(
            f"     当前价格: ¥{analysis.get('current_price', '-')} ({analysis.get('price_change_pct', 0):+.2f}%)"
        )
        print(f"     趋势信号: {analysis['trend'].get('short_term', '-')}")

    if not analyses:
        print("\n❌ 没有成功分析任何股票")
        return

    # 生成报告
    print("\n📝 正在生成报告...")
    html_report = generate_report_html(analyses)
    text_report = generate_report_text(analyses)

    # 保存报告到文件
    report_file = Path(__file__).parent.parent / "reports"
    report_file.mkdir(exist_ok=True)

    html_file = report_file / f"stock_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html_report)
    print(f"  📄 HTML报告已保存: {html_file}")

    # 发送邮件
    print(f"\n📧 正在发送邮件到 {settings.SMTP_USER}...")
    success = await send_report_email(html_report, text_report, settings.SMTP_USER)

    if success:
        print("  ✅ 邮件发送成功！")
    else:
        print("  ❌ 邮件发送失败")

    print("\n" + "=" * 70)
    print("分析完成！")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
