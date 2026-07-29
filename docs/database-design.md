# 数据库设计文档

## 数据库选型

- **主数据库**: PostgreSQL 15
- **缓存**: Redis 7
- **设计原则**: 轻量级，只用PostgreSQL存储所有数据（业务+时序）

---

## 表结构

### 1. 用户相关

#### users (用户表)
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    nickname VARCHAR(50) DEFAULT '',
    is_active BOOLEAN DEFAULT TRUE,
    is_admin BOOLEAN DEFAULT FALSE,
    email_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

#### user_email_settings (用户邮箱设置表)
```sql
CREATE TABLE user_email_settings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    email VARCHAR(255) NOT NULL,
    email_enabled BOOLEAN DEFAULT TRUE,
    push_time TIME DEFAULT '09:30',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id)
);
```

---

### 2. 股票相关

#### stocks (股票基础信息表)
```sql
CREATE TABLE stocks (
    id SERIAL PRIMARY KEY,
    code VARCHAR(10) UNIQUE NOT NULL,  -- 股票代码，如 600519
    name VARCHAR(50) NOT NULL,          -- 股票名称
    full_name VARCHAR(100),             -- 全名
    industry VARCHAR(50),               -- 所属行业
    sector VARCHAR(50),                 -- 所属板块
    listing_date DATE,                  -- 上市日期
    is_active BOOLEAN DEFAULT TRUE,     -- 是否可交易
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_stocks_code ON stocks(code);
CREATE INDEX idx_stocks_industry ON stocks(industry);
```

#### stock_daily_data (股票日K数据表 - 时序数据)
```sql
CREATE TABLE stock_daily_data (
    id BIGSERIAL PRIMARY KEY,
    stock_code VARCHAR(10) NOT NULL,
    trade_date DATE NOT NULL,
    open_price DECIMAL(10, 2),
    high_price DECIMAL(10, 2),
    low_price DECIMAL(10, 2),
    close_price DECIMAL(10, 2),
    volume BIGINT,                      -- 成交量（股）
    amount DECIMAL(15, 2),              -- 成交额（元）
    amplitude DECIMAL(5, 2),            -- 振幅 %
    change_percent DECIMAL(5, 2),       -- 涨跌幅 %
    change_amount DECIMAL(10, 2),       -- 涨跌额
    turnover_rate DECIMAL(5, 2),        -- 换手率 %
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_code, trade_date)
);

CREATE INDEX idx_daily_code_date ON stock_daily_data(stock_code, trade_date);
CREATE INDEX idx_daily_date ON stock_daily_data(trade_date);

-- 分区表（可选，数据量大时启用）
-- 按年分区，每年一张子表
```

#### stock_indicators (技术指标表)
```sql
CREATE TABLE stock_indicators (
    id BIGSERIAL PRIMARY KEY,
    stock_code VARCHAR(10) NOT NULL,
    trade_date DATE NOT NULL,

    -- MA 移动平均线
    ma5 DECIMAL(10, 2),
    ma10 DECIMAL(10, 2),
    ma20 DECIMAL(10, 2),
    ma60 DECIMAL(10, 2),

    -- MACD
    macd_dif DECIMAL(10, 4),
    macd_dea DECIMAL(10, 4),
    macd_bar DECIMAL(10, 4),
    macd_signal VARCHAR(20),  -- golden_cross, death_cross, neutral

    -- KDJ
    kdj_k DECIMAL(5, 2),
    kdj_d DECIMAL(5, 2),
    kdj_j DECIMAL(5, 2),
    kdj_signal VARCHAR(20),

    -- RSI
    rsi6 DECIMAL(5, 2),
    rsi12 DECIMAL(5, 2),
    rsi24 DECIMAL(5, 2),
    rsi_signal VARCHAR(20),

    -- BOLL 布林带
    boll_up DECIMAL(10, 2),
    boll_mid DECIMAL(10, 2),
    boll_low DECIMAL(10, 2),
    boll_position VARCHAR(20),  -- upper, middle, lower

    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_code, trade_date)
);

CREATE INDEX idx_indicators_code_date ON stock_indicators(stock_code, trade_date);
```

---

### 3. 订阅相关

#### subscriptions (股票订阅表)
```sql
CREATE TABLE subscriptions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    stock_code VARCHAR(10) NOT NULL,
    push_enabled BOOLEAN DEFAULT TRUE,
    push_time TIME DEFAULT '09:30',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, stock_code)
);

CREATE INDEX idx_subscriptions_user ON subscriptions(user_id);
CREATE INDEX idx_subscriptions_stock ON subscriptions(stock_code);
```

---

### 4. 邮件推送相关

#### email_push_records (邮件推送记录表)
```sql
CREATE TABLE email_push_records (
    id BIGSERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    email VARCHAR(255) NOT NULL,
    push_type VARCHAR(20) NOT NULL,  -- morning, evening
    stock_codes TEXT,                -- 推送的股票列表，逗号分隔
    subject VARCHAR(255),
    content TEXT,                    -- 邮件内容（HTML）
    status VARCHAR(20) DEFAULT 'pending',  -- pending, sent, failed
    error_message TEXT,
    sent_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_push_records_user ON email_push_records(user_id);
CREATE INDEX idx_push_records_status ON email_push_records(status);
CREATE INDEX idx_push_records_created ON email_push_records(created_at);
```

---

### 5. 新闻相关

#### stock_news (股票新闻表)
```sql
CREATE TABLE stock_news (
    id BIGSERIAL PRIMARY KEY,
    stock_code VARCHAR(10) NOT NULL,
    title VARCHAR(500) NOT NULL,
    content TEXT,
    source VARCHAR(100),            -- 新闻来源
    url VARCHAR(500),
    publish_time TIMESTAMP WITH TIME ZONE,
    news_type VARCHAR(20),          -- news, announcement, research
    sentiment VARCHAR(10),          -- positive, negative, neutral
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_news_stock ON stock_news(stock_code);
CREATE INDEX idx_news_time ON stock_news(publish_time);
```

---

### 6. AI分析相关

#### ai_analysis_cache (AI分析缓存表)
```sql
CREATE TABLE ai_analysis_cache (
    id BIGSERIAL PRIMARY KEY,
    stock_code VARCHAR(10) NOT NULL,
    trade_date DATE NOT NULL,
    summary TEXT,                   -- 技术面综述
    suggestion VARCHAR(500),        -- 操作建议
    risk_warning VARCHAR(500),      -- 风险提示
    key_levels JSONB,               -- 关键价位 {support: xx, resistance: xx}
    full_analysis TEXT,             -- 完整分析文本
    model_version VARCHAR(50),      -- 模型版本
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_code, trade_date)
);

CREATE INDEX idx_ai_cache_code_date ON ai_analysis_cache(stock_code, trade_date);
```

---

## 数据保留策略

| 表名 | 保留期限 | 清理方式 |
|------|----------|----------|
| stock_daily_data | 2年 | 自动清理，只保留关注股票 |
| stock_indicators | 2年 | 随日线数据一起清理 |
| email_push_records | 90天 | 定期清理历史记录 |
| stock_news | 30天 | 只保留最近新闻 |
| ai_analysis_cache | 7天 | 分析结果缓存一周 |

---

## 索引优化

### 高频查询场景

1. **获取股票最新价格**: `stock_daily_data (stock_code, trade_date)`
2. **获取用户订阅列表**: `subscriptions (user_id)`
3. **获取待发送邮件**: `email_push_records (status, created_at)`
4. **获取股票技术指标**: `stock_indicators (stock_code, trade_date)`

---

## ER图

```
users ||--o{ subscriptions : has
users ||--o{ user_email_settings : has
users ||--o{ email_push_records : generates
stocks ||--o{ stock_daily_data : has_history
stocks ||--o{ stock_indicators : has_indicators
stocks ||--o{ stock_news : has_news
stocks ||--o{ subscriptions : subscribed_by
stocks ||--o{ ai_analysis_cache : has_analysis
```

---

## 轻量级设计说明

1. **单库存储**: 所有数据存储在PostgreSQL，不另装ClickHouse
2. **精简字段**: 只保留必要字段，避免冗余
3. **合理索引**: 针对高频查询建立索引
4. **数据清理**: 定期清理过期数据，控制表大小
5. **预估容量**:
   - 10只股票 × 2年数据 ≈ 5000条日K线
   - 总数据量 < 100MB
