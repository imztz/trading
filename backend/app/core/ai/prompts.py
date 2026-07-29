"""AI分析提示词模板."""

from app.config import settings

DISCLAIMER = "免责声明：以下分析由AI基于历史数据和技术指标生成，仅供参考，不构成投资建议。股市有风险，投资需谨慎。"

OUTPUT_LANGUAGE = settings.OUTPUT_LANGUAGE

SYSTEM_PROMPT = f"""你是一位专业的股票分析师，擅长技术分析和风险控制。
所有分析必须基于提供的数据，禁止编造数字或假设未提供的信息。
如果某项数据不可用，必须明确说明"数据不可用"，禁止自行估算。
输出语言：{OUTPUT_LANGUAGE}。
{DISCLAIMER}"""

TECHNICAL_ANALYSIS_PROMPT = """请根据以下股票数据生成技术面分析。

【股票信息】
股票代码：{stock_code}
股票名称：{stock_name}
当前价格：{current_price:.2f}
涨跌幅：{change_percent:+.2f}%

【技术指标】
{indicator_description}

【趋势判断】
短期趋势：{short_term}
中期趋势：{medium_term}
趋势强度：{strength}/100
支撑位：{support_levels}
压力位：{resistance_levels}

请输出：
1. 技术面综述（100字以内）
2. 趋势判断（50字以内）
3. 关键信号（3-5条，每条20字以内）
4. 关键价位：支撑位和压力位（数值）

{disclaimer}
"""

INVESTMENT_RECOMMENDATION_PROMPT = """请综合以下分析生成投资建议。

【股票信息】
股票代码：{stock_code}
股票名称：{stock_name}
当前价格：{current_price:.2f}

【技术面分析】
{technical_summary}

【风险评估】
{risk_assessment}

请输出：
1. 综合评级（强烈买入/买入/观望/卖出/强烈卖出）
2. 综合综述（100字以内）
3. 操作建议（50字以内）
4. 风险提示（100字以内）
5. 关键价位：支撑位和压力位
6. 时间范围（短期/中期/长期）
7. 置信度（0-100）

{disclaimer}
"""
