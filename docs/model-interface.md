# 公司内部模型接口规范

## 接口信息

- **接口地址**: 由公司内部提供
- **请求方式**: HTTP POST
- **Content-Type**: `application/json`
- **认证方式**: API Key 或其他内部认证机制

## 请求格式

```json
{
  "model": "内部模型名称",
  "messages": [
    {
      "role": "system",
      "content": "你是一位专业的股票分析师..."
    },
    {
      "role": "user",
      "content": "请分析以下股票数据..."
    }
  ],
  "temperature": 0.7,
  "max_tokens": 2000
}
```

## 响应格式

```json
{
  "id": "chatcmpl-xxx",
  "object": "chat.completion",
  "created": 1699999999,
  "model": "内部模型名称",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "分析结果文本..."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 1000,
    "completion_tokens": 500,
    "total_tokens": 1500
  }
}
```

## 股票分析专用提示词

### 系统提示词

```
你是一位专业的股票分析师，擅长技术分析。请根据提供的技术指标数据，给出专业、客观的分析。

分析要求：
1. 基于数据客观分析，不要主观臆断
2. 关注主要矛盾和关键信号
3. 给出明确的操作建议（观望/关注/买入/卖出）
4. 提示主要风险点
5. 说明关键价位（支撑位/压力位）

输出格式要求：
- 技术面综述：2-3句话概括
- 操作建议：明确一句话
- 风险提示：1-2句话
- 关键价位：支撑位和压力位
```

### 用户提示词模板

```
【股票信息】
股票代码：{code}
股票名称：{name}
当前价格：{price}
涨跌幅：{change_percent}%

【技术指标】
MACD：DIF={macd_dif}, DEA={macd_dea}, 柱状图={macd_bar}
KDJ：K={kdj_k}, D={kdj_d}, J={kdj_j}
RSI(6)：{rsi6}
均线：MA5={ma5}, MA10={ma10}, MA20={ma20}, MA60={ma60}
布林带：上轨={boll_up}, 中轨={boll_mid}, 下轨={boll_low}

【趋势判断】
短期趋势：{short_term}
中期趋势：{medium_term}

请给出专业分析。
```

## 代码集成示例

```python
import httpx
from typing import Dict, Any

class InternalModelClient:
    """公司内部模型客户端"""

    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

    async def analyze_stock(
        self,
        stock_data: Dict[str, Any]
    ) -> Dict[str, str]:
        """分析股票数据"""

        # 构建提示词
        system_prompt = "..."
        user_prompt = self._build_prompt(stock_data)

        # 调用模型
        payload = {
            "model": "your-model-name",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 2000
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/v1/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=60.0
            )
            response.raise_for_status()
            result = response.json()

        # 解析结果
        content = result["choices"][0]["message"]["content"]
        return self._parse_analysis(content)

    def _build_prompt(self, data: Dict) -> str:
        """构建提示词"""
        return f"""
【股票信息】
股票代码：{data['code']}
股票名称：{data['name']}
...
"""

    def _parse_analysis(self, content: str) -> Dict[str, str]:
        """解析模型返回的分析文本"""
        # 解析结构化输出
        return {
            "summary": "...",
            "suggestion": "...",
            "risk_warning": "...",
            "key_levels": {...}
        }
```

## 注意事项

1. **Context Length**: 200k tokens，足够处理大量股票数据
2. **调用频率**: 根据公司策略设置限流
3. **错误处理**: 模型调用失败时应有降级方案（使用模板生成分析）
4. **缓存策略**: 分析结果缓存24小时，避免重复调用
5. **成本监控**: 记录token使用量

## 环境变量配置

```bash
# 公司内部模型配置
INTERNAL_MODEL_URL=http://your-internal-model-api-endpoint
INTERNAL_MODEL_KEY=your-api-key
INTERNAL_MODEL_NAME=your-model-name
```
