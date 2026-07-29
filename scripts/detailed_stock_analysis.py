#!/usr/bin/env python3
"""
股票深度分析工具 - 详细版
使用方法: python scripts/detailed_stock_analysis.py 300763 002384 688825
"""

import logging
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

import requests

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# 禁用 AKShare 的日志输出
logging.getLogger("akshare").setLevel(logging.WARNING)


def print_separator(title: str = ""):
    """打印分隔线"""
    print("\n" + "=" * 80)
    if title:
        print(f"📊 {title}")
    print("=" * 80)


def safe_float(value, default=0):
    """安全转换为float"""
    try:
        return float(value) if value and value != "" else default
    except:
        return default


def safe_int(value, default=0):
    """安全转换为int"""
    try:
        return int(float(value)) if value and value != "" else default
    except:
        return default


def get_stock_realtime_tencent(codes: List[str]) -> Dict[str, Dict]:
    """使用腾讯财经接口获取实时行情"""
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
                results[code] = {
                    "code": code,
                    "name": parts[1],
                    "price": safe_float(parts[3]),
                    "yesterday_close": safe_float(parts[4]),
                    "open": safe_float(parts[5]),
                    "high": safe_float(parts[33]),
                    "low": safe_float(parts[34]),
                    "volume": safe_int(parts[36]),
                    "amount": safe_float(parts[37]),
                    "change_percent": safe_float(parts[32]),
                    "change_amount": safe_float(parts[31]),
                    "buy_volume": safe_int(parts[10]),  # 内盘
                    "sell_volume": safe_int(parts[11]),  # 外盘
                    "pe": parts[39] if parts[39] else "N/A",
                    "pb": parts[46] if parts[46] else "N/A",
                    "market_cap": safe_float(parts[44]) / 10000,  # 亿元
                    "float_cap": safe_float(parts[45]) / 10000,  # 流通市值
                    "turnover": safe_float(parts[38]),  # 换手率
                    "total_shares": safe_int(parts[13]),  # 总股本
                    "float_shares": safe_int(parts[14]),  # 流通股本
                    "high_52w": safe_float(parts[35]),  # 52周最高
                    "low_52w": safe_float(parts[36]),  # 52周最低
                    "eps": safe_float(parts[28]),  # 每股收益
                    "bps": safe_float(parts[29]),  # 每股净资产
                }
    except Exception as e:
        logger.error(f"获取实时行情失败: {e}")

    return results


def get_stock_news_akshare(code: str, limit: int = 5) -> List[Dict]:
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
                    "title": str(row.get("新闻标题", "")),
                    "content": str(row.get("新闻内容", ""))[:300],
                    "source": str(row.get("文章来源", "东方财富")),
                    "url": str(row.get("新闻链接", "")),
                    "time": str(row.get("发布时间", "")),
                }
            )
        return news_list
    except Exception as e:
        logger.error(f"获取新闻失败 {code}: {e}")
        return []


def analyze_market_sentiment(data: Dict) -> Dict:
    """分析市场情绪"""
    change = data["change_percent"]
    turnover = data["turnover"]
    buy_volume = data.get("buy_volume", 0)
    sell_volume = data.get("sell_volume", 0)

    # 涨跌判断
    if change >= 9.5:
        price_trend = "🔥 涨停"
    elif change >= 5:
        price_trend = "🚀 强势上涨"
    elif change > 0:
        price_trend = "📈 上涨"
    elif change > -5:
        price_trend = "📉 下跌"
    elif change > -9.5:
        price_trend = "🔻 大幅下跌"
    else:
        price_trend = "❄️ 跌停"

    # 活跃度判断
    if turnover > 15:
        activity = "🔥 极度活跃"
    elif turnover > 8:
        activity = "⚡ 非常活跃"
    elif turnover > 3:
        activity = "📊 活跃"
    elif turnover > 1:
        activity = "🟡 一般"
    else:
        activity = "🔵 冷清"

    # 资金流向（内外盘）
    if buy_volume > sell_volume * 1.2:
        capital_flow = "💰 资金流入"
    elif sell_volume > buy_volume * 1.2:
        capital_flow = "💸 资金流出"
    else:
        capital_flow = "⚖️ 资金平衡"

    # 估值判断
    pe = data.get("pe", "N/A")
    try:
        pe_val = float(pe)
        if pe_val < 0:
            valuation = "📉 亏损"
        elif pe_val < 15:
            valuation = "💎 低估值"
        elif pe_val < 30:
            valuation = "🟡 合理估值"
        elif pe_val < 60:
            valuation = "🟠 偏高估值"
        else:
            valuation = "🔴 高估值"
    except:
        valuation = "❓ 无法判断"

    return {
        "price_trend": price_trend,
        "activity": activity,
        "capital_flow": capital_flow,
        "valuation": valuation,
        "buy_sell_ratio": buy_volume / sell_volume if sell_volume > 0 else 1,
    }


def calculate_technical_signals(data: Dict) -> Dict:
    """计算技术信号（基于当日价格行为）"""
    price = data["price"]
    open_p = data["open"]
    high = data["high"]
    low = data["low"]
    yesterday = data["yesterday_close"]

    # 价格位置（日内）
    day_range = high - low
    if day_range > 0:
        position = (price - low) / day_range * 100
    else:
        position = 50

    # K线形态
    body = price - open_p
    upper_shadow = high - max(price, open_p)
    lower_shadow = min(price, open_p) - low

    if abs(body) < day_range * 0.1:
        candle = "➖ 十字星"
    elif body > 0 and upper_shadow < body * 0.3 and lower_shadow < body * 0.3:
        candle = "🟩 大阳线"
    elif body < 0 and upper_shadow < abs(body) * 0.3 and lower_shadow < abs(body) * 0.3:
        candle = "🟥 大阴线"
    elif body > 0:
        candle = "🟩 阳线"
    else:
        candle = "🟥 阴线"

    # 关键位置突破
    signals = []
    if price > yesterday * 1.095:
        signals.append("🎯 涨停")
    if price > high * 0.995:
        signals.append("🔝 接近日内高点")
    if price < low * 1.005:
        signals.append("🔙 接近日内低点")
    if abs(price - yesterday) / yesterday < 0.005:
        signals.append("🔄 平盘整理")

    return {
        "position": position,
        "candle": candle,
        "signals": signals,
        "support": low,
        "resistance": high,
    }


def analyze_stock_detailed(code: str, data: Dict):
    """详细分析单只股票"""
    print(f"\n🏢 {code} {data['name']}")
    print("-" * 80)

    # ========== 实时行情 ==========
    print("\n📈 实时行情")
    print(f"  最新价:     {data['price']:>10.2f} 元")
    print(f"  涨跌幅:     {data['change_percent']:>+10.2f} %")
    print(f"  涨跌额:     {data['change_amount']:>+10.2f} 元")
    print(f"  开盘价:     {data['open']:>10.2f} 元")
    print(f"  最高价:     {data['high']:>10.2f} 元")
    print(f"  最低价:     {data['low']:>10.2f} 元")
    print(f"  昨收价:     {data['yesterday_close']:>10.2f} 元")

    # ========== 成交数据 ==========
    print("\n💹 成交数据")
    print(f"  成交量:     {data['volume']:,} 股")
    print(f"  成交额:     {data['amount']/10000:>10.2f} 万元")
    print(f"  换手率:     {data['turnover']:>10.2f} %")
    print(f"  内盘:       {data.get('buy_volume', 0):,} 股")
    print(f"  外盘:       {data.get('sell_volume', 0):,} 股")

    # ========== 估值指标 ==========
    print("\n📊 估值指标")
    print(f"  市盈率(PE): {data['pe']:>10}")
    print(f"  市净率(PB): {data['pb']:>10}")
    print(f"  每股收益:   {data.get('eps', 0):>10.2f} 元")
    print(f"  每股净资产: {data.get('bps', 0):>10.2f} 元")
    print(f"  总市值:     {data['market_cap']:>10.2f} 亿元")
    print(f"  流通市值:   {data['float_cap']:>10.2f} 亿元")

    # ========== 价格区间 ==========
    print("\n📏 价格区间")
    print(f"  52周最高:   {data.get('high_52w', 0):>10.2f} 元")
    print(f"  52周最低:   {data.get('low_52w', 0):>10.2f} 元")
    current = data["price"]
    high_52w = data.get("high_52w", current)
    low_52w = data.get("low_52w", current)
    if high_52w > low_52w:
        position_52w = (current - low_52w) / (high_52w - low_52w) * 100
        print(f"  52周位置:   {position_52w:>10.1f} %")

    # ========== 市场情绪分析 ==========
    sentiment = analyze_market_sentiment(data)
    print("\n💭 市场情绪")
    print(f"  价格趋势:   {sentiment['price_trend']}")
    print(f"  成交活跃度: {sentiment['activity']}")
    print(f"  资金流向:   {sentiment['capital_flow']}")
    print(f"  估值水平:   {sentiment['valuation']}")
    print(f"  内外盘比:   {sentiment['buy_sell_ratio']:>10.2f}")

    # ========== 技术信号 ==========
    tech = calculate_technical_signals(data)
    print("\n📐 技术信号")
    print(f"  K线形态:    {tech['candle']}")
    print(f"  日内位置:   {tech['position']:>10.1f} %")
    print(f"  支撑位:     {tech['support']:>10.2f} 元")
    print(f"  压力位:     {tech['resistance']:>10.2f} 元")
    if tech["signals"]:
        print(f"  特殊信号:   {', '.join(tech['signals'])}")

    # ========== 波动分析 ==========
    amplitude = (data["high"] - data["low"]) / data["yesterday_close"] * 100
    print("\n📉 波动分析")
    print(f"  今日振幅:   {amplitude:>10.2f} %")
    print(f"  距最高价:   {((data['price'] - data['high']) / data['high'] * 100):>+10.2f} %")
    print(f"  距最低价:   {((data['price'] - data['low']) / data['low'] * 100):>+10.2f} %")

    # ========== 相关新闻 ==========
    print("\n📰 相关资讯")
    news_list = get_stock_news_akshare(code, limit=3)
    if news_list:
        for i, news in enumerate(news_list, 1):
            print(f"\n  [{i}] {news['title']}")
            print(f"      来源: {news['source']} | 时间: {news['time']}")
            print(f"      链接: {news['url']}")
            # 显示内容摘要
            content = news["content"][:150]
            if content:
                print(f"      摘要: {content}...")
    else:
        print("  暂无相关资讯")

    # ========== 操作建议 ==========
    print("\n💡 综合分析")
    score = 50
    reasons = []

    if data["change_percent"] > 0:
        score += 10
        reasons.append("上涨")
    if data["turnover"] > 3:
        score += 10
        reasons.append("活跃")
    if sentiment["buy_sell_ratio"] > 1.1:
        score += 10
        reasons.append("资金流入")
    if "低估值" in sentiment["valuation"] or "合理估值" in sentiment["valuation"]:
        score += 10
        reasons.append("估值合理")

    if score >= 80:
        suggestion = "🟢 积极关注 - 多因素利好"
    elif score >= 60:
        suggestion = "🟡 适度参与 - 部分利好"
    elif score >= 40:
        suggestion = "🟡 观望为主 - 中性偏谨慎"
    else:
        suggestion = "🔴 注意风险 - 多因素不利"

    print(f"  综合评分:   {score}/100")
    print(f"  利好因素:   {', '.join(reasons) if reasons else '暂无'}")
    print(f"  操作建议:   {suggestion}")


def main():
    """主函数"""
    # 获取命令行参数
    if len(sys.argv) > 1:
        stock_codes = sys.argv[1:]
    else:
        stock_codes = ["300763", "002384", "688825"]

    print_separator("股票深度分析报告")
    print(f"分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"分析股票: {', '.join(stock_codes)}")

    # 获取实时行情
    print("\n🔄 正在获取实时行情...")
    stock_data = get_stock_realtime_tencent(stock_codes)

    if not stock_data:
        print("❌ 获取行情数据失败")
        return

    # 分析每只股票
    for code in stock_codes:
        if code in stock_data:
            analyze_stock_detailed(code, stock_data[code])
        else:
            print(f"\n❌ 未找到 {code} 的数据")

    # 汇总对比
    if len(stock_data) > 1:
        print_separator("股票对比汇总")
        print(f"\n{'代码':<10}{'名称':<12}{'最新价':<12}{'涨跌幅':<12}{'换手率':<10}{'趋势'}")
        print("-" * 80)
        for code in stock_codes:
            if code in stock_data:
                d = stock_data[code]
                trend = "🚀" if d["change_percent"] > 5 else "📈" if d["change_percent"] > 0 else "📉"
                print(
                    f"{d['code']:<10}{d['name']:<12}{d['price']:<12.2f}"
                    f"{d['change_percent']:<+12.2f}%{d['turnover']:<10.2f}%{trend}"
                )

    print_separator("报告完成")
    print("⚠️ 免责声明：本分析仅供参考，不构成投资建议。投资有风险，入市需谨慎。")
    print("\n📌 关于资讯链接：")
    print("   邮件中的新闻链接可能因以下原因无法打开：")
    print("   1. 邮件客户端拦截了外部链接")
    print("   2. 链接需要复制到浏览器打开")
    print("   3. 部分新闻链接有时效性")
    print("   建议直接访问东方财富网查看相关资讯")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n分析被中断")
    except Exception as e:
        logger.error(f"程序异常: {e}")
        import traceback

        traceback.print_exc()
