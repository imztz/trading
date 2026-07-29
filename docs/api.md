# API 接口文档

## 分析接口

### 获取技术指标

```
GET /api/v1/analysis/{code}/indicators
```

返回股票的 MACD、KDJ、RSI、BOLL、MA 等技术指标。

### 获取趋势分析

```
GET /api/v1/analysis/{code}/trend
```

返回短期/中期趋势、趋势强度、支撑压力位、买卖信号。

### 获取 AI 分析

```
GET /api/v1/analysis/{code}/ai-summary?force_refresh=false
```

返回基于技术指标的 AI 分析说明，支持缓存和强制刷新。

### 获取综合分析报告

```
GET /api/v1/analysis/{code}/report
```

返回包含行情、技术指标、趋势、AI 分析的综合报告。

### 获取多智能体完整分析

```
GET /api/v1/analysis/{code}/full
```

返回多智能体流水线分析结果，包含：
- 技术面/基本面/情绪/新闻分析师报告
- 多空辩论案例
- 风险管理评估
- 交易提案
- 投资组合经理最终决策

### 获取分析状态

```
GET /api/v1/analysis/{code}/status
```

返回当前分析状态（当前为同步执行，主要用于前端进度展示）。

## 数据供应商配置

通过环境变量 `DATA_VENDORS` 配置数据供应商顺序：

```bash
DATA_VENDORS=akshare,mock
```

## AI 配置

```bash
AI_TEMPERATURE=0.2
OUTPUT_LANGUAGE=中文
```
