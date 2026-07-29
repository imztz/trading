#!/usr/bin/env python3
"""
股票分析工具 - 直接分析指定股票
使用方法: python scripts/analyze_stocks.py 300763 002384 688825
"""

import asyncio
import logging
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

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
    print("\n" + "=" * 70)
    if title:
        print(f"📊 {title}")
    print("=" * 70)


def print_stock_header(code: str, name: str):
    """打印股票标题"""
    print(f"\n{'─' * 70}")
    print(f"🏢 {code} {name}")
    print(f"{'─' * 70}")


def analyze_stock(code: str) -> Optional[Dict]:
    """分析单只股票"""
    try:
        import akshare as ak
        import numpy as np
        import pandas as pd

        # 获取股票基本信息
        try:
            stock_info = ak.stock_individual_info_em(symbol=code)
            name = (
                stock_info[stock_info["item"] == "股票简称"]["value"].values[0]
                if not stock_info.empty
                else "未知"
            )
        except:
            name = "未知"

        print_stock_header(code, name)

        # 获取实时行情
        df_spot = ak.stock_zh_a_spot_em()
        stock_spot = df_spot[df_spot["代码"] == code]

        if stock_spot.empty:
            print(f"❌ 未找到股票 {code} 的实时行情数据")
            return None

        row = stock_spot.iloc[0]

        # 打印实时行情
        print("\n📈 实时行情:")
        print(f"  最新价: {row['最新价']:>10}  元")
        print(f"  涨跌幅: {row['涨跌幅']:>10}  %")
        print(f"  涨跌额: {row['涨跌额']:>10}  元")
        print(f"  开盘价: {row['今开']:>10}  元")
        print(f"  最高价: {row['最高']:>10}  元")
        print(f"  最低价: {row['最低']:>10}  元")
        print(f"  昨收价: {row['昨收']:>10}  元")
        print(f"  成交量: {row['成交量']:>10}  手")
        print(f"  成交额: {row['成交额']:>10.0f}  万元")
        print(f"  换手率: {row['换手率']:>10}  %")
        print(f"  市盈率: {row['市盈率-动态']:>10}")
        print(f"  总市值: {row['总市值']:>10.2f}  亿元")
        print(f"  流通市值: {row['流通市值']:>10.2f}  亿元")

        # 获取历史数据计算技术指标
        end_date = datetime.now().strftime("%Y%m%d")
        start_date = (datetime.now() - timedelta(days=120)).strftime("%Y%m%d")

        df_hist = ak.stock_zh_a_hist(
            symbol=code, start_date=start_date, end_date=end_date, adjust="qfq"
        )

        if df_hist.empty or len(df_hist) < 30:
            print(f"\n⚠️ 历史数据不足，无法计算技术指标")
            return None

        # 计算技术指标
        close = df_hist["收盘"].values
        high = df_hist["最高"].values
        low = df_hist["最低"].values

        # 计算MA均线
        ma5 = pd.Series(close).rolling(window=5).mean().iloc[-1]
        ma10 = pd.Series(close).rolling(window=10).mean().iloc[-1]
        ma20 = pd.Series(close).rolling(window=20).mean().iloc[-1]
        ma60 = pd.Series(close).rolling(window=60).mean().iloc[-1]

        # 计算MACD
        exp1 = pd.Series(close).ewm(span=12, adjust=False).mean()
        exp2 = pd.Series(close).ewm(span=26, adjust=False).mean()
        macd_dif = exp1 - exp2
        macd_dea = macd_dif.ewm(span=9, adjust=False).mean()
        macd_bar = (macd_dif - macd_dea) * 2

        # 计算KDJ
        low_list = pd.Series(low).rolling(window=9, min_periods=9).min()
        high_list = pd.Series(high).rolling(window=9, min_periods=9).max()
        rsv = (pd.Series(close) - low_list) / (high_list - low_list) * 100
        k = rsv.ewm(com=2, adjust=False).mean()
        d = k.ewm(com=2, adjust=False).mean()
        j = 3 * k - 2 * d

        # 计算RSI
        delta = pd.Series(close).diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=6).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=6).mean()
        rs = gain / loss
        rsi6 = 100 - (100 / (1 + rs))

        gain12 = (delta.where(delta > 0, 0)).rolling(window=12).mean()
        loss12 = (-delta.where(delta < 0, 0)).rolling(window=12).mean()
        rs12 = gain12 / loss12
        rsi12 = 100 - (100 / (1 + rs12))

        # 计算BOLL
        ma20_series = pd.Series(close).rolling(window=20).mean()
        std20 = pd.Series(close).rolling(window=20).std()
        boll_up = ma20_series + 2 * std20
        boll_mid = ma20_series
        boll_low = ma20_series - 2 * std20

        # 打印技术指标
        print("\n📉 技术指标:")
        print(f"\n  【均线系统】")
        print(f"    MA5:  {ma5:>8.2f}  {'🟢 上方' if close[-1] > ma5 else '🔴 下方'}")
        print(f"    MA10: {ma10:>8.2f}  {'🟢 上方' if close[-1] > ma10 else '🔴 下方'}")
        print(f"    MA20: {ma20:>8.2f}  {'🟢 上方' if close[-1] > ma20 else '🔴 下方'}")
        print(f"    MA60: {ma60:>8.2f}  {'🟢 上方' if close[-1] > ma60 else '🔴 下方'}")

        # 均线排列判断
        if ma5 > ma10 > ma20 > ma60:
            ma_trend = "多头排列 📈"
        elif ma5 < ma10 < ma20 < ma60:
            ma_trend = "空头排列 📉"
        else:
            ma_trend = "震荡整理 ➡️"
        print(f"    趋势: {ma_trend}")

        print(f"\n  【MACD】")
        print(f"    DIF:  {macd_dif.iloc[-1]:>8.3f}")
        print(f"    DEA:  {macd_dea.iloc[-1]:>8.3f}")
        print(f"    MACD: {macd_bar.iloc[-1]:>8.3f}")
        macd_signal = (
            "🟢 金叉"
            if macd_dif.iloc[-1] > macd_dea.iloc[-1] and macd_dif.iloc[-2] <= macd_dea.iloc[-2]
            else "🔴 死叉"
            if macd_dif.iloc[-1] < macd_dea.iloc[-1] and macd_dif.iloc[-2] >= macd_dea.iloc[-2]
            else "🟡 多头"
            if macd_dif.iloc[-1] > macd_dea.iloc[-1]
            else "🟡 空头"
        )
        print(f"    信号: {macd_signal}")

        print(f"\n  【KDJ】")
        print(f"    K: {k.iloc[-1]:>8.2f}")
        print(f"    D: {d.iloc[-1]:>8.2f}")
        print(f"    J: {j.iloc[-1]:>8.2f}")
        kdj_status = "🔴 超买" if k.iloc[-1] > 80 else "🟢 超卖" if k.iloc[-1] < 20 else "🟡 中性"
        print(f"    状态: {kdj_status}")

        print(f"\n  【RSI】")
        print(f"    RSI6:  {rsi6.iloc[-1]:>8.2f}")
        print(f"    RSI12: {rsi12.iloc[-1]:>8.2f}")
        rsi_status = "🔴 超买" if rsi6.iloc[-1] > 70 else "🟢 超卖" if rsi6.iloc[-1] < 30 else "🟡 中性"
        print(f"    状态: {rsi_status}")

        print(f"\n  【布林带 BOLL】")
        print(f"    上轨: {boll_up.iloc[-1]:>8.2f}")
        print(f"    中轨: {boll_mid.iloc[-1]:>8.2f}")
        print(f"    下轨: {boll_low.iloc[-1]:>8.2f}")
        current_price = close[-1]
        if current_price > boll_up.iloc[-1]:
            boll_pos = "🔴 突破上轨 (超买)"
        elif current_price < boll_low.iloc[-1]:
            boll_pos = "🟢 跌破下轨 (超卖)"
        else:
            position_pct = (
                (current_price - boll_low.iloc[-1]) / (boll_up.iloc[-1] - boll_low.iloc[-1]) * 100
            )
            boll_pos = f"🟡 中轨附近 ({position_pct:.1f}%)"
        print(f"    位置: {boll_pos}")

        # 趋势分析
        print("\n📊 趋势分析:")

        # 短期趋势 (5-10天)
        short_trend = "上涨" if close[-1] > close[-5] else "下跌" if close[-1] < close[-5] else "盘整"
        short_change = (close[-1] - close[-5]) / close[-5] * 100
        print(f"  短期趋势(5日): {short_trend} ({short_change:+.2f}%)")

        # 中期趋势 (20天)
        mid_trend = "上涨" if close[-1] > close[-20] else "下跌" if close[-1] < close[-20] else "盘整"
        mid_change = (close[-1] - close[-20]) / close[-20] * 100
        print(f"  中期趋势(20日): {mid_trend} ({mid_change:+.2f}%)")

        # 综合评分
        score = 50  # 基础分
        if close[-1] > ma5:
            score += 5
        if close[-1] > ma20:
            score += 5
        if close[-1] > ma60:
            score += 5
        if macd_dif.iloc[-1] > macd_dea.iloc[-1]:
            score += 5
        if k.iloc[-1] < 80 and k.iloc[-1] > 20:
            score += 5
        if rsi6.iloc[-1] < 70 and rsi6.iloc[-1] > 30:
            score += 5
        if short_trend == "上涨":
            score += 10
        if mid_trend == "上涨":
            score += 10

        print(f"\n💡 综合评分: {score}/100")

        if score >= 80:
            suggestion = "🟢 强势 - 可以考虑买入"
        elif score >= 60:
            suggestion = "🟡 偏多 - 关注机会"
        elif score >= 40:
            suggestion = "🟡 中性 - 观望为主"
        elif score >= 20:
            suggestion = "🟠 偏空 - 谨慎操作"
        else:
            suggestion = "🔴 弱势 - 考虑减仓"

        print(f"   建议: {suggestion}")

        # 关键价位
        print(f"\n🎯 关键价位:")
        print(f"  支撑位: {boll_low.iloc[-1]:.2f} / {ma20:.2f}")
        print(f"  压力位: {boll_up.iloc[-1]:.2f} / {high[-5:].max():.2f}")

        return {
            "code": code,
            "name": name,
            "price": close[-1],
            "score": score,
            "suggestion": suggestion,
        }

    except Exception as e:
        logger.error(f"分析股票 {code} 失败: {e}")
        print(f"❌ 分析失败: {e}")
        return None


def main():
    """主函数"""
    # 获取命令行参数，如果没有则使用默认股票
    if len(sys.argv) > 1:
        stock_codes = sys.argv[1:]
    else:
        stock_codes = ["300763", "002384", "688825"]

    print_separator("股票技术分析报告")
    print(f"分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"分析股票: {', '.join(stock_codes)}")

    results = []
    for code in stock_codes:
        result = analyze_stock(code)
        if result:
            results.append(result)

    # 汇总
    if len(results) > 1:
        print_separator("分析汇总")
        print(f"\n{'代码':<10}{'名称':<12}{'当前价':<10}{'评分':<8}{'建议'}")
        print("-" * 70)
        for r in results:
            print(
                f"{r['code']:<10}{r['name']:<12}{r['price']:<10.2f}{r['score']:<8}{r['suggestion']}"
            )

    print_separator("报告完成")
    print("⚠️ 免责声明：本分析仅供参考，不构成投资建议。投资有风险，入市需谨慎。")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n分析被中断")
    except Exception as e:
        logger.error(f"程序异常: {e}")
        import traceback

        traceback.print_exc()
