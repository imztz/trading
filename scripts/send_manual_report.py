#!/usr/bin/env python3
"""
手动生成并发送股票晨报
不依赖数据库，直接使用实时数据
"""

import asyncio
import sys
from datetime import date, datetime
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))

import logging

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

import requests

from backend.app.config import settings
from backend.app.core.notifications.email_sender import EmailConfig, EmailSender


def get_stock_realtime_tencent(codes):
    """获取股票实时行情"""
    code_list = []
    for code in codes:
        if code.startswith("6"):
            code_list.append(f"sh{code}")
        else:
            code_list.append(f"sz{code}")

    code_str = ",".join(code_list)
    url = f"http://qt.gtimg.cn/q={code_str}"

    results = {}
    try:
        response = requests.get(url, timeout=10)
        response.encoding = "gbk"
        data = response.text

        for line in data.strip().split(";")[:-1]:
            if not line.strip():
                continue
            parts = line.split("~")
            if len(parts) > 40:
                code = parts[2]
                try:
                    results[code] = {
                        "code": code,
                        "name": parts[1],
                        "price": float(parts[3]) if parts[3] else 0,
                        "yesterday_close": float(parts[4]) if parts[4] else 0,
                        "open": float(parts[5]) if parts[5] else 0,
                        "high": float(parts[33]) if parts[33] else 0,
                        "low": float(parts[34]) if parts[34] else 0,
                        "volume": int(float(parts[36])) if parts[36] else 0,
                        "amount": float(parts[37]) if parts[37] else 0,
                        "change_percent": float(parts[32]) if parts[32] else 0,
                        "pe": parts[39] if parts[39] else "N/A",
                        "pb": parts[46] if parts[46] else "N/A",
                        "turnover": float(parts[38]) if parts[38] else 0,
                    }
                except:
                    continue
    except Exception as e:
        logger.error(f"获取实时行情失败: {e}")

    return results


def get_stock_news(code, limit=3):
    """获取股票新闻"""
    try:
        import akshare as ak

        df = ak.stock_news_em(symbol=code)

        if df.empty:
            return []

        news_list = []
        for _, row in df.head(limit).iterrows():
            news_list.append(
                {
                    "title": str(row.get("新闻标题", "") or row.get("标题", "")),
                    "source": str(row.get("文章来源", "") or row.get("来源", "东方财富")),
                    "url": str(row.get("新闻链接", "") or row.get("链接", "")),
                    "time": str(row.get("发布时间", ""))[:10],
                }
            )
        return news_list
    except Exception as e:
        logger.error(f"获取新闻失败 {code}: {e}")
        return []


def generate_html_report(report_date, stocks_data):
    """生成HTML格式晨报"""
    weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][report_date.weekday()]

    html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>股票晨报 - {report_date}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background-color: #ffffff;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            border-bottom: 2px solid #e8e8e8;
            padding-bottom: 20px;
            margin-bottom: 25px;
        }}
        .header h1 {{
            color: #1890ff;
            margin: 0 0 10px 0;
            font-size: 24px;
        }}
        .header .date {{
            color: #666;
            font-size: 14px;
        }}
        .stock-section {{
            margin-bottom: 30px;
            padding: 20px;
            background-color: #fafafa;
            border-radius: 6px;
            border-left: 4px solid #1890ff;
        }}
        .stock-title {{
            font-size: 18px;
            font-weight: bold;
            color: #262626;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
        }}
        .stock-code {{
            color: #666;
            font-weight: normal;
            margin-left: 10px;
            font-size: 14px;
        }}
        .price-change {{
            margin-left: auto;
            font-size: 20px;
            font-weight: bold;
        }}
        .price-up {{ color: #f5222d; }}
        .price-down {{ color: #52c41a; }}
        .section-title {{
            font-size: 14px;
            font-weight: bold;
            color: #1890ff;
            margin: 15px 0 10px 0;
        }}
        .data-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 10px;
            margin: 10px 0;
        }}
        .data-item {{
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #f0f0f0;
        }}
        .data-label {{ color: #666; font-size: 13px; }}
        .data-value {{ font-weight: 500; font-size: 13px; }}
        .news-list {{ margin: 10px 0; }}
        .news-item {{
            padding: 10px 0;
            border-bottom: 1px solid #f0f0f0;
            font-size: 13px;
        }}
        .news-item:last-child {{ border-bottom: none; }}
        .news-title {{
            color: #262626;
            text-decoration: none;
            display: block;
            margin-bottom: 5px;
            line-height: 1.5;
        }}
        .news-source {{
            color: #999;
            font-size: 11px;
        }}
        .suggestion {{
            background-color: #e6f7ff;
            border: 1px solid #91d5ff;
            border-radius: 6px;
            padding: 12px 15px;
            margin: 10px 0;
            color: #096dd9;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #e8e8e8;
            color: #999;
            font-size: 12px;
        }}
        .disclaimer {{
            background-color: #f5f5f5;
            border-radius: 4px;
            padding: 10px;
            margin-top: 15px;
            font-size: 11px;
            color: #666;
            text-align: center;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📈 股票晨报</h1>
            <div class="date">{report_date.strftime('%Y年%m月%d日')} {weekday}</div>
        </div>
"""

    # 添加每只股票的数据
    for code, data in stocks_data.items():
        price_class = "price-up" if data["change_percent"] >= 0 else "price-down"
        change_sign = "+" if data["change_percent"] >= 0 else ""

        # 获取新闻
        news_list = get_stock_news(code, limit=3)
        news_html = ""
        if news_list:
            news_html = '<div class="section-title">📰 相关资讯</div><div class="news-list">'
            for news in news_list:
                news_html += f"""
                <div class="news-item">
                    <a href="{news['url']}" class="news-title" target="_blank">{news['title']}</a>
                    <span class="news-source">{news['source']} · {news['time']}</span>
                </div>
                """
            news_html += "</div>"
        else:
            news_html = '<div class="section-title">📰 相关资讯</div><p style="font-size:13px;color:#999;">暂无相关资讯</p>'

        # 综合建议
        score = 50
        if data["change_percent"] > 0:
            score += 15
        if data["turnover"] > 3:
            score += 10
        if data["change_percent"] > 5:
            score += 10

        if score >= 80:
            suggestion = "🟢 积极关注 - 强势上涨，成交活跃"
        elif score >= 60:
            suggestion = "🟡 适度参与 - 走势良好，关注机会"
        elif score >= 40:
            suggestion = "🟡 观望为主 - 走势平稳，等待方向"
        else:
            suggestion = "🔴 谨慎操作 - 走势偏弱，注意风险"

        html += f"""
        <div class="stock-section">
            <div class="stock-title">
                {data['name']}
                <span class="stock-code">{code}</span>
                <span class="price-change {price_class}">
                    {data['price']:.2f} ({change_sign}{data['change_percent']:.2f}%)
                </span>
            </div>

            <div class="section-title">📊 行情数据</div>
            <div class="data-grid">
                <div class="data-item">
                    <span class="data-label">开盘价</span>
                    <span class="data-value">{data['open']:.2f}</span>
                </div>
                <div class="data-item">
                    <span class="data-label">最高价</span>
                    <span class="data-value">{data['high']:.2f}</span>
                </div>
                <div class="data-item">
                    <span class="data-label">最低价</span>
                    <span class="data-value">{data['low']:.2f}</span>
                </div>
                <div class="data-item">
                    <span class="data-label">昨收价</span>
                    <span class="data-value">{data['yesterday_close']:.2f}</span>
                </div>
                <div class="data-item">
                    <span class="data-label">成交量</span>
                    <span class="data-value">{data['volume']:,}股</span>
                </div>
                <div class="data-item">
                    <span class="data-label">换手率</span>
                    <span class="data-value">{data['turnover']:.2f}%</span>
                </div>
                <div class="data-item">
                    <span class="data-label">市盈率</span>
                    <span class="data-value">{data['pe']}</span>
                </div>
                <div class="data-item">
                    <span class="data-label">市净率</span>
                    <span class="data-value">{data['pb']}</span>
                </div>
            </div>

            <div class="suggestion">
                💡 {suggestion}
            </div>

            {news_html}
        </div>
"""

    html += """
        <div class="footer">
            <p>股票数据分析平台</p>
            <div class="disclaimer">
                此为AI自动生成分析，仅供参考，不构成投资建议。股市有风险，投资需谨慎。
            </div>
        </div>
    </div>
</body>
</html>
"""

    return html


def generate_text_report(report_date, stocks_data):
    """生成纯文本格式晨报"""
    weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][report_date.weekday()]

    text = f"【股票晨报】{report_date.strftime('%Y年%m月%d日')} {weekday}\n"
    text += "=" * 60 + "\n\n"

    for code, data in stocks_data.items():
        change_sign = "+" if data["change_percent"] >= 0 else ""

        # 综合建议
        score = 50
        if data["change_percent"] > 0:
            score += 15
        if data["turnover"] > 3:
            score += 10

        if score >= 80:
            suggestion = "积极关注"
        elif score >= 60:
            suggestion = "适度参与"
        elif score >= 40:
            suggestion = "观望为主"
        else:
            suggestion = "谨慎操作"

        text += f"📌 {data['name']} ({code})\n"
        text += "-" * 60 + "\n"
        text += f"最新价: {data['price']:.2f} ({change_sign}{data['change_percent']:.2f}%)\n"
        text += f"开盘价: {data['open']:.2f}  最高价: {data['high']:.2f}  最低价: {data['low']:.2f}\n"
        text += f"成交量: {data['volume']:,}股  换手率: {data['turnover']:.2f}%\n"
        text += f"市盈率: {data['pe']}  市净率: {data['pb']}\n"
        text += f"建议: {suggestion}\n\n"

        # 添加新闻
        news_list = get_stock_news(code, limit=2)
        if news_list:
            text += "相关资讯:\n"
            for i, news in enumerate(news_list, 1):
                text += f"  {i}. [{news['source']}] {news['title']}\n"
            text += "\n"

    text += "=" * 60 + "\n"
    text += "此为AI自动生成分析，仅供参考，不构成投资建议。\n"
    text += "股市有风险，投资需谨慎。\n"
    text += "股票数据分析平台\n"

    return text


async def send_daily_report(to_email: str):
    """发送晨报"""
    print("\n" + "=" * 70)
    print(f"📧 正在生成并发送晨报到: {to_email}")
    print("=" * 70)

    # 获取股票数据
    stock_codes = ["300763", "002384", "688825"]
    print(f"\n🔄 正在获取股票数据: {', '.join(stock_codes)}")
    stocks_data = get_stock_realtime_tencent(stock_codes)

    if not stocks_data:
        print("❌ 获取股票数据失败")
        return False

    print(f"✅ 成功获取 {len(stocks_data)} 只股票数据")

    # 生成报告
    report_date = date.today()
    print("\n📝 正在生成HTML报告...")
    html_content = generate_html_report(report_date, stocks_data)

    print("📝 正在生成文本报告...")
    text_content = generate_text_report(report_date, stocks_data)

    # 发送邮件
    print("\n📤 正在发送邮件...")
    sender = EmailSender()

    success = await sender.send_email(
        to_email=to_email,
        subject=f"【股票晨报】{report_date.strftime('%m月%d日')} 关注股票行情速递",
        html_content=html_content,
        text_content=text_content,
    )

    if success:
        print(f"\n✅ 晨报发送成功！请检查 {to_email} 收件箱")
        print(f"\n📊 报告包含以下内容:")
        for code, data in stocks_data.items():
            change_sign = "+" if data["change_percent"] >= 0 else ""
            print(
                f"   • {data['name']}({code}): {data['price']:.2f} ({change_sign}{data['change_percent']:.2f}%)"
            )
    else:
        print(f"\n❌ 晨报发送失败")

    return success


def main():
    """主函数"""
    # 默认发送到配置的邮箱
    to_email = settings.SMTP_USER  # 默认使用配置的邮箱

    if len(sys.argv) > 1:
        to_email = sys.argv[1]

    print("=" * 70)
    print("📈 股票数据分析平台 - 手动晨报发送")
    print("=" * 70)
    print(f"收件邮箱: {to_email}")
    print(f"发送时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    try:
        asyncio.run(send_daily_report(to_email))
    except KeyboardInterrupt:
        print("\n\n已取消")
    except Exception as e:
        logger.error(f"发送失败: {e}")
        import traceback

        traceback.print_exc()

    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
