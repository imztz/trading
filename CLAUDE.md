# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

股票数据分析与邮件推送平台 - 轻量级方案，提供专业的股票技术分析、智能解读和每日邮件晨报服务。

See `plan.md` for detailed project plan and architecture.

## Tech Stack (轻量级方案)

- **Backend**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL (业务数据 + 时序数据)
- **Cache**: Redis (轻量级，<100MB)
- **Task Scheduler**: APScheduler (纯Python，无需Celery)
- **Frontend**: Vue3 + Element Plus + ECharts
- **Data Source**: AKShare (免费A股数据源)
- **AI**: 公司内部模型（分析说明生成）
- **Email**: SMTP (QQ邮箱/163邮箱)

**资源占用**: 内存 < 1GB，磁盘 < 3GB

## Development Commands

### Setup
```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 复制环境变量
cp .env.example .env
# 编辑 .env 填写配置（Claude API Key + 邮箱SMTP）
```

### Run Development Server
```bash
# 启动后端服务（开发模式）
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

# 启动前端开发服务器
cd frontend && npm run dev
```

### Database
```bash
# 启动 PostgreSQL
brew services start postgresql@14

# 启动 Redis
brew services start redis

# 数据库迁移
alembic revision --autogenerate -m "description"
alembic upgrade head

# 初始化基础数据
python scripts/init_db.py
```

### Testing
```bash
# 运行所有测试
pytest

# 运行特定模块测试
pytest backend/tests/test_analysis.py

# 运行并生成覆盖率报告
pytest --cov=backend --cov-report=html
```

### Frontend
```bash
cd frontend
npm install
npm run dev      # 开发服务器
npm run build    # 生产构建
```

## Project Structure

```
backend/                    # FastAPI后端
├── app/
│   ├── main.py            # 应用入口
│   ├── config.py          # 配置管理
│   ├── api/               # API路由
│   │   └── v1/
│   │       ├── stocks.py       # 股票接口
│   │       ├── analysis.py     # 分析接口
│   │       └── subscriptions.py # 订阅接口
│   ├── services/          # 业务逻辑
│   │   ├── stock_service.py
│   │   ├── analysis_service.py
│   │   └── email_service.py
│   ├── models/            # 数据模型
│   ├── core/              # 核心模块
│   │   ├── analysis/      # 技术指标计算
│   │   ├── data/          # 数据获取(AKShare)
│   │   ├── ai/            # AI分析生成
│   │   └── notifications/ # 邮件推送
│   └── db/                # 数据库连接
├── scheduler.py           # APScheduler定时任务
└── tests/

frontend/                  # Vue3前端
├── src/
│   ├── views/
│   │   ├── StockList.vue
│   │   ├── StockAnalysis.vue
│   │   └── Subscriptions.vue
│   └── components/
│       ├── KLineChart.vue
│       └── AnalysisCard.vue

crawler/                   # 新闻爬虫
└── news_spider.py

scripts/                   # 工具脚本
├── init_db.py
└── test_email.py
```

## Key Implementation Notes

### 1. 轻量级架构设计
- ✅ 使用 **APScheduler** 代替 Celery（减少一个服务）
- ✅ 使用 **PostgreSQL** 存储所有数据（不另装ClickHouse）
- ✅ 只缓存 **关注股票** 的数据（最多10只）
- ✅ 内存占用 **< 1GB**

### 2. 股票数据源 (AKShare)
- 使用 AKShare 作为唯一数据源（免费、Python原生）
- 封装在 `backend/app/core/data/akshare_client.py`
- 只获取用户关注的股票数据，非全市场

### 3. 技术指标计算 (TA-Lib)
- 使用 TA-Lib 库计算指标
- 封装在 `backend/app/core/analysis/indicators.py`
- 常用指标: MACD, KDJ, RSI, BOLL, MA

### 4. AI 分析生成 (公司内部模型)
- 使用公司内部模型生成分析说明
- 提示词模板在 `backend/app/core/ai/prompts.py`
- 根据内部模型接口进行适配

### 5. 定时任务 (APScheduler)
- 使用 APScheduler 替代 Celery
- 配置在 `backend/scheduler.py`
- 定时任务: 每天9:30推送晨报
- A股交易日判断（跳过周末和节假日）

### 6. 邮件推送系统
- **支持邮箱**: QQ邮箱(smtp.qq.com) / 163邮箱(smtp.163.com)
- **授权码**: 需要在邮箱设置中开启SMTP并获取授权码
- **晨报生成**: `backend/app/core/notifications/report_generator.py`
- **邮件发送**: `backend/app/core/notifications/email_sender.py`
- **模板**: Jinja2 (HTML + 纯文本双版本)

## Environment Variables

```bash
# 数据库
DATABASE_URL=postgresql://user:pass@localhost/stock_db
REDIS_URL=redis://localhost:6379/0

# 邮件配置 - QQ邮箱
SMTP_HOST=smtp.qq.com
SMTP_PORT=587
SMTP_USER=your_qq@qq.com
SMTP_PASSWORD=your_qq_authorization_code
EMAIL_FROM_NAME=股票晨报

# 或者邮件配置 - 163邮箱
# SMTP_HOST=smtp.163.com
# SMTP_PORT=587
# SMTP_USER=your_email@163.com
# SMTP_PASSWORD=your_163_authorization_code

# 其他
DEBUG=true
LOG_LEVEL=info
```

### 邮箱配置说明

**QQ邮箱:**
1. 登录 mail.qq.com → 设置 → 账户
2. 开启 "IMAP/SMTP服务"
3. 获取 **16位授权码**（不是QQ密码）
4. 使用 `smtp.qq.com:587`

**163邮箱:**
1. 登录 mail.163.com → 设置 → POP3/SMTP/IMAP
2. 开启 "SMTP服务"
3. 获取 **授权码**
4. 使用 `smtp.163.com:587`

## Coding Standards

- 使用 Black 格式化代码: `black backend/`
- 类型注解: 所有函数必须有类型提示
- 文档字符串: 公共函数必须有 docstring
- 测试覆盖: 核心逻辑必须有单元测试（目标>80%）

## Common Tasks

### 添加新的技术指标
1. 在 `backend/app/core/analysis/indicators.py` 实现计算函数
2. 添加单元测试
3. 更新 API 接口暴露新指标

### 测试邮件发送
```bash
# 手动测试邮件发送
python scripts/test_email.py --stock 600519 --email your@qq.com

# 查看邮件发送日志
tail -f logs/app.log | grep email
```

### 手动触发定时任务（测试）
```bash
# 在Python shell中
from backend.scheduler import send_daily_reports
send_daily_reports()  # 手动触发晨报发送
```

### 修改数据库模型
1. 修改 `backend/app/models/` 中的模型
2. 生成迁移: `alembic revision --autogenerate -m "desc"`
3. 检查迁移文件，确认无误后执行: `alembic upgrade head`

### 添加新的邮件模板
1. 在 `backend/app/core/notifications/templates/` 创建 HTML/TXT 文件
2. 使用 Jinja2 语法，传入股票数据字典
3. 在 `report_generator.py` 中调用模板渲染
4. 测试邮件渲染效果

## Resource Limits

- **最大关注股票数**: 10只（控制数据量和邮件大小）
- **历史数据保留**: 1年（控制数据库大小）
- **API调用频率**: 每分钟最多60次（AKShare限制）
- **邮件发送频率**: 每日9:30自动发送（A股交易日）
