# 股票数据分析与邮件推送平台

> 轻量级个人股票分析工具，提供技术分析、智能解读和每日邮件晨报服务。

## 功能特性

- 📊 **股票数据分析** - MACD、KDJ、RSI、BOLL、MA等技术指标计算
- 🤖 **智能分析说明** - AI生成专业的技术面解读和操作建议
- 📧 **邮件晨报推送** - 每日9:30自动推送关注股票的行情分析和新闻
- 🌐 **Web界面** - 简洁的Vue3前端，查看K线图和分析报告

## 技术栈

- **后端**: FastAPI + SQLAlchemy + APScheduler
- **数据库**: PostgreSQL (业务+时序数据) + Redis (缓存)
- **前端**: Vue3 + Element Plus + ECharts
- **数据源**: AKShare (免费A股数据)
- **AI模型**: 公司内部模型
- **邮件**: SMTP (QQ邮箱/163邮箱)

## 快速开始

### 1. 环境准备

确保已安装：
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+ (或使用 Docker)
- Redis 6+ (或使用 Docker)

### 2. 启动数据库（使用 Docker）

```bash
docker-compose up -d
```

### 3. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 填入你的配置（邮箱SMTP、内部模型接口等）
```

### 4. 安装依赖

```bash
# 后端
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 前端
cd frontend
npm install
```

### 5. 初始化数据库

```bash
alembic upgrade head
python scripts/init_db.py
```

### 6. 启动服务

```bash
# 后端
uvicorn backend.app.main:app --reload

# 前端（新终端）
cd frontend
npm run dev
```

访问 http://localhost:5173 查看前端页面。

## 项目结构

```
.
├── backend/           # FastAPI后端
│   ├── app/
│   │   ├── api/       # API路由
│   │   ├── core/      # 核心模块（分析、数据、AI、邮件）
│   │   ├── models/    # 数据模型
│   │   └── services/  # 业务逻辑
│   └── scheduler.py   # 定时任务
├── frontend/          # Vue3前端
├── crawler/           # 新闻爬虫
├── scripts/           # 工具脚本
├── plan.md            # 详细项目计划
└── CLAUDE.md          # 开发指南
```

## 配置说明

### 邮箱配置

支持 QQ邮箱 和 163邮箱：

**QQ邮箱:**
1. 登录 mail.qq.com → 设置 → 账户
2. 开启 "IMAP/SMTP服务"
3. 获取 **16位授权码**
4. 配置到 .env 文件

**163邮箱:**
1. 登录 mail.163.com → 设置 → POP3/SMTP/IMAP
2. 开启 "SMTP服务"
3. 获取 **授权码**
4. 配置到 .env 文件

### 公司内部模型配置

在 `.env` 中配置内部模型接口：
```bash
INTERNAL_MODEL_URL=http://your-internal-model-api
INTERNAL_MODEL_KEY=your-api-key
```

## 使用指南

### 1. 添加关注的股票

登录后，在"股票列表"页面搜索股票代码或名称，点击"关注"。

### 2. 查看技术分析

进入股票详情页，查看：
- K线图和技术指标
- AI生成的分析说明
- 操作建议和风险提示

### 3. 配置邮件推送

在"个人中心"：
1. 绑定邮箱地址
2. 开启"每日晨报"开关
3. 选择推送时间（默认9:30）

### 4. 手动测试邮件

```bash
python scripts/test_email.py --stock 600519 --email your@qq.com
```

## 开发计划

见 [plan.md](plan.md) 详细开发路线图，共4个Phase，预计10周完成。

## 资源占用

- **内存**: < 1GB
- **磁盘**: < 3GB
- **最大关注股票**: 10只
- **历史数据保留**: 1年

## 免责声明

本项目提供的股票分析仅供参考，不构成投资建议。股市有风险，投资需谨慎。

## License

MIT
