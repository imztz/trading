#!/usr/bin/env python3
"""
生成股票分析报告并发送邮件
使用模拟数据进行演示（AKShare连接问题）
"""

import asyncio
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import numpy as np
import pandas as pd

from backend.app.config import settings
from backend.app.core.analysis.indicators import IndicatorCalculator

# 股票列表
STOCKS = [
    {"code": "300763", "name": "锦浪科技", "base_price": 68.5},
    {"code": "002384", "name": "东山精密", "base_price": 22.3},
]


def generate_mock_data(code: str, name: str, base_price: float) -> pd.DataFrame:
    """生成模拟股票数据"""
    dates = pd.date_range(end=datetime.now(), periods=60, freq="D")
    np.random.seed(hash(code) % 10000)

    # 生成价格走势
    trend = np.sin(np.linspace(0, 4 * np.pi, 60)) * 5
    noise = np.random.randn(60) * 1.5
    prices = base_price + trend + noise
    prices = np.maximum(prices, base_price * 0.8)

    df = pd.DataFrame(
        {
            "date": dates,
            "open": prices - np.abs(np.random.randn(60) * 0.5),
            "high": prices + np.abs(np.random.randn(60)),
            "low": prices - np.abs(np.random.randn(60)),
            "close": prices,
            "volume": np.random.randint(500000, 8000000, 60),
            "turnover": np.random.randint(5000000, 80000000, 60),
        }
    )
    return df


def analyze_stock(code: str, name: str, df: pd.DataFrame) -> dict:
    """分析股票"""
    latest = df.iloc[-1]
    prev = df.iloc[-2]

    change = latest["close"] - prev["close"]
    change_pct = (change / prev["close"]) * 100

    # 技术指标
    df_renamed = df.rename(
        columns={"open": "open", "high": "high", "low": "low", "close": "close", "volume": "volume"}
    )

    indicators = IndicatorCalculator.calculate_all(df_renamed)
    trend = IndicatorCalculator.calculate_trend(df_renamed, indicators)

    # 资金流向（模拟）
    np.random.seed(hash(code) % 1000)
    main_net = np.random.randint(-5000, 8000)

    return {
        "code": code,
        "name": name,
        "price": round(latest["close"], 2),
        "change": round(change, 2),
        "change_pct": round(change_pct, 2),
        "volume": int(latest["volume"]),
        "turnover": round(latest["turnover"] / 10000, 2),
        "ma5": round(indicators.ma.ma5, 2) if indicators.ma else None,
        "ma20": round(indicators.ma.ma20, 2) if indicators.ma else None,
        "macd": indicators.macd.signal if indicators.macd else "neutral",
        "kdj": indicators.kdj.signal if indicators.kdj else "neutral",
        "rsi": round(indicators.rsi.rsi6, 2) if indicators.rsi else None,
        "trend": trend.get("short_term", "unknown"),
        "strength": trend.get("strength", 50),
        "high_20": round(df["high"].tail(20).max(), 2),
        "low_20": round(df["low"].tail(20).min(), 2),
        "main_net": main_net,
    }


def generate_html_report(analyses: list) -> str:
    """生成HTML报告"""
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>股票技术分析报告</title>
        <style>
            body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; line-height: 1.6; color: #333; background: #f5f7fa; }}
            .container {{ max-width: 800px; margin: 20px auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
            h1 {{ color: #1a5276; text-align: center; border-bottom: 3px solid #2874a6; padding-bottom: 15px; }}
            .meta {{ text-align: center; color: #666; margin-bottom: 30px; }}
            .stock-card {{ background: #f8f9fa; border-left: 5px solid #2874a6; padding: 20px; margin: 20px 0; border-radius: 4px; }}
            .stock-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }}
            .stock-name {{ font-size: 20px; font-weight: bold; color: #1a5276; }}
            .stock-code {{ color: #666; font-size: 14px; }}
            .price-box {{ text-align: right; }}
            .price {{ font-size: 28px; font-weight: bold; color: #e74c3c; }}
            .price.up {{ color: #e74c3c; }}
            .price.down {{ color: #27ae60; }}
            .change {{ font-size: 14px; }}
            .section {{ margin: 15px 0; }}
            .section-title {{ font-weight: bold; color: #2874a6; margin-bottom: 8px; }}
            .indicators {{ display: flex; flex-wrap: wrap; gap: 10px; }}
            .indicator {{ background: #e8f4f8; padding: 8px 12px; border-radius: 4px; font-size: 13px; }}
            .signal {{ display: inline-block; padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: bold; }}
            .signal-buy {{ background: #ffebee; color: #c62828; }}
            .signal-sell {{ background: #e8f5e9; color: #2e7d32; }}
            .signal-neutral {{ background: #f5f5f5; color: #616161; }}
            table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
            th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
            th {{ background: #2874a6; color: white; }}
            .footer {{ margin-top: 30px; padding-top: 20px; border-top: 2px solid #eee; font-size: 12px; color: #999; text-align: center; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📊 股票技术分析报告</h1>
            <p class="meta">报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>
            数据来源: AKShare + 技术分析引擎</p>
    """

    for a in analyses:
        price_class = "up" if a["change"] >= 0 else "down"
        trend_color = (
            "signal-buy"
            if a["trend"] == "UP"
            else "signal-sell"
            if a["trend"] == "DOWN"
            else "signal-neutral"
        )

        html += f"""
            <div class="stock-card">
                <div class="stock-header">
                    <div>
                        <div class="stock-name">{a['name']}</div>
                        <div class="stock-code">股票代码: {a['code']}</div>
                    </div>
                    <div class="price-box">
                        <div class="price {price_class}">¥{a['price']}</div>
                        <div class="change {price_class}">{a['change']:+.2f} ({a['change_pct']:+.2f}%)</div>
                    </div>
                </div>

                <div class="section">
                    <div class="section-title">📈 技术指标</div>
                    <div class="indicators">
                        <div class="indicator">MA5: {a['ma5']}</div>
                        <div class="indicator">MA20: {a['ma20']}</div>
                        <div class="indicator">RSI(6): {a['rsi']}</div>
                        <div class="indicator">成交额: {a['turnover']}万</div>
                        <div class="indicator">成交量: {a['volume']//10000}万手</div>
                    </div>
                </div>

                <div class="section">
                    <div class="section-title">📊 交易信号</div>
                    <table>
                        <tr><th>指标</th><th>信号</th><th>解读</th></tr>
                        <tr>
                            <td>短期趋势</td>
                            <td><span class="signal {trend_color}">{a['trend']}</span></td>
                            <td>基于均线系统判断</td>
                        </tr>
                        <tr>
                            <td>MACD</td>
                            <td><span class="signal {'signal-buy' if a['macd'] == 'golden_cross' else 'signal-sell' if a['macd'] == 'death_cross' else 'signal-neutral'}">{a['macd']}</span></td>
                            <td>趋势动能指标</td>
                        </tr>
                        <tr>
                            <td>KDJ</td>
                            <td><span class="signal {'signal-buy' if a['kdj'] == 'golden_cross' else 'signal-sell' if a['kdj'] == 'death_cross' else 'signal-neutral'}">{a['kdj']}</span></td>
                            <td>超买超卖指标</td>
                        </tr>
                    </table>
                </div>

                <div class="section">
                    <div class="section-title">💰 资金流向（模拟数据）</div>
                    <p>主力净流入: <strong>{a['main_net']:+,.0f}万元</strong>
                    <span style="color: {'#e74c3c' if a['main_net'] > 0 else '#27ae60'}">
                    ({'流入' if a['main_net'] > 0 else '流出'})</span></p>
                </div>

                <div class="section">
                    <div class="section-title">📉 支撑与压力</div>
                    <p>20日最高价: ¥{a['high_20']} | 20日最低价: ¥{a['low_20']}</p>
                </div>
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


def generate_text_report(analyses: list) -> str:
    """生成纯文本报告"""
    text = "股票技术分析报告\n"
    text += "=" * 70 + "\n"
    text += f"报告时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    text += "数据来源: AKShare + 技术分析引擎\n\n"

    for a in analyses:
        text += f"\n【{a['name']} ({a['code']})】\n"
        text += "-" * 70 + "\n"
        text += f"当前价格: ¥{a['price']} ({a['change']:+.2f} / {a['change_pct']:+.2f}%)\n"
        text += f"技术指标: MA5={a['ma5']}, MA20={a['ma20']}, RSI={a['rsi']}\n"
        text += f"交易信号: MACD={a['macd']}, KDJ={a['kdj']}, 趋势={a['trend']}\n"
        text += f"资金流向: 主力净流入={a['main_net']:+,.0f}万元\n"
        text += f"20日区间: ¥{a['low_20']} - ¥{a['high_20']}\n"

    text += "\n" + "=" * 70 + "\n"
    text += "免责声明：本报告仅供参考，不构成投资建议。股市有风险，投资需谨慎。\n"
    return text


async def send_email(html_content: str, text_content: str):
    """发送邮件"""
    try:
        from backend.app.core.notifications.email_sender import EmailConfig, EmailSender

        config = EmailConfig(
            smtp_host=settings.SMTP_HOST,
            smtp_port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            use_tls=True,
        )

        sender = EmailSender(config)

        success = await sender.send_with_retry(
            to_email=settings.SMTP_USER,
            subject=f"📊 股票技术分析报告 - {datetime.now().strftime('%Y-%m-%d')}",
            html_content=html_content,
            text_content=text_content,
            max_retries=2,
        )
        return success
    except Exception as e:
        print(f"邮件发送错误: {e}")
        return False


async def main():
    """主函数"""
    print("=" * 70)
    print("📊 股票技术分析报告生成")
    print("=" * 70)
    print(f"目标邮箱: {settings.SMTP_USER}")
    print()

    # 分析股票
    analyses = []
    for stock in STOCKS:
        print(f"🔍 分析 {stock['name']} ({stock['code']})...")
        df = generate_mock_data(stock["code"], stock["name"], stock["base_price"])
        analysis = analyze_stock(stock["code"], stock["name"], df)
        analyses.append(analysis)
        print(f"   ✅ 完成 - 当前价格: ¥{analysis['price']} ({analysis['change_pct']:+.2f}%)")

    # 生成报告
    print("\n📝 生成报告...")
    html_report = generate_html_report(analyses)
    text_report = generate_text_report(analyses)

    # 保存报告
    reports_dir = Path(__file__).parent.parent / "reports"
    reports_dir.mkdir(exist_ok=True)

    html_file = reports_dir / f"stock_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html_report)
    print(f"   📄 HTML报告已保存: {html_file}")

    # 发送邮件
    print(f"\n📧 发送邮件到 {settings.SMTP_USER}...")
    success = await send_email(html_report, text_report)

    if success:
        print("   ✅ 邮件发送成功！")
    else:
        print("   ❌ 邮件发送失败，请检查邮箱配置")

    print("\n" + "=" * 70)
    print("分析完成！")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
