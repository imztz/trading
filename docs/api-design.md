# API 接口设计文档

## 基础信息

- **Base URL**: `http://localhost:8000/api/v1`
- **Content-Type**: `application/json`
- **认证方式**: JWT Token (Bearer)

## 接口列表

### 1. 股票相关接口

#### 1.1 获取股票列表
```http
GET /stocks
```

**Query Parameters:**
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认1 |
| size | int | 否 | 每页数量，默认20 |
| keyword | string | 否 | 搜索关键词（代码/名称） |
| industry | string | 否 | 行业筛选 |

**Response:**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total": 5000,
    "items": [
      {
        "code": "600519",
        "name": "贵州茅台",
        "industry": "白酒",
        "price": 1680.00,
        "change_percent": 2.35,
        "market_cap": 2100000000000
      }
    ]
  }
}
```

#### 1.2 获取股票详情
```http
GET /stocks/{code}
```

**Response:**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "code": "600519",
    "name": "贵州茅台",
    "industry": "白酒",
    "listing_date": "2001-08-27",
    "price": 1680.00,
    "change_percent": 2.35,
    "volume": 125600,
    "turnover": 2110000000,
    "market_cap": 2100000000000,
    "pe_ratio": 28.5,
    "pb_ratio": 8.2
  }
}
```

#### 1.3 获取股票K线数据
```http
GET /stocks/{code}/kline
```

**Query Parameters:**
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| period | string | 否 | 周期: day/week/month，默认day |
| start_date | string | 否 | 开始日期 YYYY-MM-DD |
| end_date | string | 否 | 结束日期 YYYY-MM-DD |
| limit | int | 否 | 返回条数，默认100 |

**Response:**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "code": "600519",
    "period": "day",
    "items": [
      {
        "date": "2026-07-23",
        "open": 1650.00,
        "high": 1695.00,
        "low": 1642.00,
        "close": 1680.00,
        "volume": 125600
      }
    ]
  }
}
```

---

### 2. 技术分析接口

#### 2.1 获取技术指标
```http
GET /analysis/{code}/indicators
```

**Query Parameters:**
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| indicators | string | 否 | 指标列表，逗号分隔，默认all |

**Response:**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "code": "600519",
    "date": "2026-07-23",
    "indicators": {
      "MA": {
        "MA5": 1665.20,
        "MA10": 1648.50,
        "MA20": 1620.30,
        "MA60": 1580.00
      },
      "MACD": {
        "DIF": 12.5,
        "DEA": 8.3,
        "MACD": 8.4,
        "signal": "golden_cross"
      },
      "KDJ": {
        "K": 65.2,
        "D": 58.4,
        "J": 78.8,
        "signal": "neutral"
      },
      "RSI": {
        "RSI6": 58.0,
        "RSI12": 55.5,
        "RSI24": 52.0,
        "signal": "neutral"
      },
      "BOLL": {
        "UP": 1720.00,
        "MID": 1650.00,
        "LOW": 1580.00,
        "position": "upper"
      }
    }
  }
}
```

#### 2.2 获取趋势分析
```http
GET /analysis/{code}/trend
```

**Response:**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "code": "600519",
    "trends": {
      "short_term": "UP",
      "medium_term": "UP",
      "long_term": "CONSOLIDATION"
    },
    "strength": 75,
    "support_levels": [1620, 1580, 1500],
    "resistance_levels": [1700, 1750, 1800],
    "signals": [
      {
        "type": "buy",
        "indicator": "MACD",
        "description": "MACD金叉形成",
        "confidence": 0.8
      }
    ]
  }
}
```

#### 2.3 获取AI分析说明
```http
GET /analysis/{code}/ai-summary
```

**Response:**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "code": "600519",
    "summary": "技术面整体偏多，MACD金叉形成，短期趋势向上",
    "suggestion": "可继续持有，关注1700元压力位",
    "risk_warning": "大盘处于高位，注意控制仓位",
    "key_levels": {
      "support": 1620,
      "resistance": 1700
    },
    "generated_at": "2026-07-24T09:30:00"
  }
}
```

#### 2.4 获取综合分析报告
```http
GET /analysis/{code}/report
```

**Response:** 整合上述所有分析数据的完整报告

---

### 3. 订阅管理接口

#### 3.1 获取关注列表
```http
GET /subscriptions
```

**Response:**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "max_limit": 10,
    "current_count": 3,
    "items": [
      {
        "id": 1,
        "stock_code": "600519",
        "stock_name": "贵州茅台",
        "push_enabled": true,
        "push_time": "09:30",
        "created_at": "2026-07-20T10:00:00"
      }
    ]
  }
}
```

#### 3.2 添加关注
```http
POST /subscriptions
```

**Request Body:**
```json
{
  "stock_code": "600519",
  "push_enabled": true,
  "push_time": "09:30"
}
```

#### 3.3 取消关注
```http
DELETE /subscriptions/{id}
```

#### 3.4 更新推送设置
```http
PUT /subscriptions/{id}
```

**Request Body:**
```json
{
  "push_enabled": true,
  "push_time": "09:30"
}
```

---

### 4. 用户相关接口

#### 4.1 用户注册
```http
POST /auth/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123",
  "nickname": "股票小白"
}
```

#### 4.2 用户登录
```http
POST /auth/login
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "Bearer",
    "expires_in": 86400,
    "user": {
      "id": 1,
      "email": "user@example.com",
      "nickname": "股票小白"
    }
  }
}
```

#### 4.3 获取用户信息
```http
GET /users/me
```

#### 4.4 更新用户信息
```http
PUT /users/me
```

#### 4.5 更新邮箱设置
```http
PUT /users/email-settings
```

**Request Body:**
```json
{
  "email": "user@qq.com",
  "email_enabled": true
}
```

---

## 错误码定义

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 429 | 请求过于频繁 |
| 500 | 服务器内部错误 |

## 错误响应格式

```json
{
  "code": 400,
  "message": "股票代码格式错误",
  "detail": {
    "field": "stock_code",
    "error": "必须为6位数字"
  }
}
```
