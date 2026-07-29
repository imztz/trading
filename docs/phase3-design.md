# Phase 3: 邮件推送系统设计文档

## 一、概述

### 1.1 目标
实现每日自动邮件推送功能，将关注股票的技术分析、AI解读和相关新闻推送到用户邮箱。

### 1.2 核心功能
- 📧 **邮件发送服务**：支持 SMTP (QQ/163邮箱)
- 📰 **晨报生成**：整合股票数据、技术指标、AI分析、新闻
- ⏰ **定时任务**：每日9:30自动触发（A股交易日）
- 🕷️ **新闻爬虫**：获取股票相关新闻
- 🎨 **邮件模板**：HTML + 纯文本双版本

### 1.3 技术选型
- **定时任务**: APScheduler (轻量级，无需Celery)
- **邮件发送**: aiosmtplib (异步SMTP)
- **模板引擎**: Jinja2
- **新闻源**: AKShare + 东方财富爬虫

---

## 二、架构设计

### 2.1 数据流

```
┌─────────────────────────────────────────────────────────────┐
│                     APScheduler 定时任务                      │
│                      (每日 9:30 触发)                         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                    晨报生成服务                               │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │ 获取订阅列表 │ │ 获取股票数据 │ │ 获取新闻    │           │
│  │ (PostgreSQL)│ │ (数据库/API)│ │ (爬虫)      │           │
│  └──────┬──────┘ └──────┬──────┘ └──────┬──────┘           │
└─────────┼───────────────┼───────────────┼───────────────────┘
          │               │               │
          ▼               ▼               ▼
┌─────────────────────────────────────────────────────────────┐
│                    内容整合生成                               │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │ 昨日行情    │ │ 技术分析    │ │ AI解读      │           │
│  │ (日K数据)   │ │ (指标计算)  │ │ (模型生成)  │           │
│  └─────────────┘ └─────────────┘ └─────────────┘           │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    模板渲染                                   │
│              Jinja2 (HTML + 纯文本)                          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    邮件发送服务                               │
│              aiosmtplib (异步SMTP)                           │
│              支持 QQ/163/企业邮箱                             │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    发送记录存储                               │
│              PostgreSQL (email_push_records)                 │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 模块划分

```
backend/app/core/notifications/
├── __init__.py
├── email_sender.py          # 邮件发送服务
├── report_generator.py      # 晨报生成器
├── news_fetcher.py          # 新闻获取
└── templates/               # 邮件模板
    ├── daily_report.html    # HTML模板
    └── daily_report.txt     # 纯文本模板

backend/scheduler.py         # APScheduler 定时任务配置
```

---

## 三、详细设计

### 3.1 邮件发送服务 (email_sender.py)

#### 功能
- 异步发送邮件
- 支持 HTML + 纯文本双版本
- 连接池管理
- 错误重试机制
- 发送日志记录

#### 配置
```python
@dataclass
class EmailConfig:
    smtp_host: str          # smtp.qq.com / smtp.163.com
    smtp_port: int          # 587 (TLS) / 465 (SSL)
    username: str           # 邮箱地址
    password: str           # 授权码（非登录密码）
    use_tls: bool = True    # 是否使用TLS
    timeout: int = 30       # 超时时间
```

#### 接口
```python
class EmailSender:
    async def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str = None,
    ) -> bool

    async def send_bulk(
        self,
        recipients: List[str],
        subject: str,
        html_content: str,
        text_content: str = None,
    ) -> Dict[str, bool]  # email -> success
```

### 3.2 晨报生成器 (report_generator.py)

#### 功能
- 为单个用户生成晨报
- 聚合多只股票信息
- 数据格式化处理
- 缓存支持

#### 数据流程
```python
async def generate_daily_report(user_id: int) -> DailyReport:
    # 1. 获取用户订阅列表
    subscriptions = await get_user_subscriptions(user_id)

    # 2. 获取邮箱设置
    email_settings = await get_email_settings(user_id)

    # 3. 为每只股票生成数据
    stock_reports = []
    for sub in subscriptions:
        report = await generate_stock_report(sub.stock_code)
        stock_reports.append(report)

    # 4. 渲染模板
    html = render_template('daily_report.html',
                          date=today,
                          stocks=stock_reports)
    text = render_template('daily_report.txt',
                          date=today,
                          stocks=stock_reports)

    return DailyReport(
        user_id=user_id,
        email=email_settings.email,
        subject=f"【股票晨报】{today.strftime('%m月%d日')}",
        html_content=html,
        text_content=text,
    )
```

#### 单只股票报告内容
```python
@dataclass
class StockReport:
    code: str
    name: str

    # 昨日行情
    yesterday: dict  # open, high, low, close, volume, change_percent

    # 技术指标
    indicators: dict  # MA, MACD, KDJ, RSI, BOLL

    # AI分析
    ai_summary: str
    ai_suggestion: str
    ai_risk: str
    key_levels: dict  # support, resistance

    # 相关新闻
    news: List[dict]  # title, source, url

    # 今日开盘（如有）
    today_open: Optional[dict]
```

### 3.3 新闻获取 (news_fetcher.py)

#### 功能
- 获取单只股票相关新闻
- 去重和清洗
- 热度排序
- 缓存机制

#### 数据源
1. **AKShare** (主)
   - `ak.stock_news_em(symbol)` - 东方财富个股新闻
   - 优点：免费、Python原生
   - 限制：可能有频率限制

2. **备用爬虫** (fallback)
   - 东方财富网站爬虫
   - 新浪财经 RSS

#### 接口
```python
class NewsFetcher:
    async def get_stock_news(
        self,
        code: str,
        limit: int = 5,
        days: int = 1,      # 几天内的新闻
    ) -> List[NewsItem]

    async def get_hot_news(
        self,
        limit: int = 10,
    ) -> List[NewsItem]     # 市场热点
```

#### 新闻字段
```python
@dataclass
class NewsItem:
    title: str
    content: str          # 摘要或全文
    source: str           # 来源：东方财富、新浪财经等
    url: str
    publish_time: datetime
    sentiment: str = "neutral"  # positive/negative/neutral
    relevance: float = 1.0      # 相关度 0-1
```

### 3.4 定时任务 (scheduler.py)

#### 功能
- 每日9:30触发邮件推送
- A股交易日判断（跳过周末和节假日）
- 异常处理和重试
- 任务日志记录

#### APScheduler 配置
```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = AsyncIOScheduler()

# 每日9:30执行
scheduler.add_job(
    send_daily_reports,
    trigger=CronTrigger(hour=9, minute=30),
    id='daily_morning_report',
    replace_existing=True,
)

# 可选：收盘后17:00发送晚报
scheduler.add_job(
    send_evening_reports,
    trigger=CronTrigger(hour=17, minute=0),
    id='daily_evening_report',
    replace_existing=True,
)
```

#### 任务执行流程
```python
async def send_daily_reports():
    """发送每日晨报"""
    logger.info("开始执行每日晨报推送任务")

    # 1. 检查是否为交易日
    if not is_trading_day():
        logger.info("今天不是交易日，跳过推送")
        return

    # 2. 获取所有启用邮件推送的用户
    users = await get_users_with_email_enabled()

    # 3. 为每个用户生成并发送邮件
    for user in users:
        try:
            # 生成晨报
            report = await report_generator.generate_daily_report(user.id)

            # 发送邮件
            success = await email_sender.send_email(
                to_email=report.email,
                subject=report.subject,
                html_content=report.html_content,
                text_content=report.text_content,
            )

            # 记录发送结果
            await record_push_result(user.id, success)

        except Exception as e:
            logger.error(f"发送给用户 {user.id} 失败: {e}")
            await record_push_result(user.id, False, error=str(e))

    logger.info("每日晨报推送任务完成")
```

#### 交易日判断
```python
def is_trading_day(date: Optional[datetime] = None) -> bool:
    """
    判断是否为A股交易日

    1. 周末不是交易日
    2. 法定节假日不是交易日（需要节假日数据）
    """
    if date is None:
        date = datetime.now()

    # 周末
    if date.weekday() >= 5:  # 5=周六, 6=周日
        return False

    # 法定节假日（简化版，可用AKShare获取交易日历）
    holidays = get_holidays(date.year)
    if date.date() in holidays:
        return False

    return True
```

### 3.5 邮件模板

#### HTML 模板特点
- 响应式设计（支持手机和PC查看）
- 清晰的视觉层次
- 数据可视化（涨跌颜色区分）
- 中文优化排版

#### 模板变量
```html
<!-- daily_report.html -->
<h1>股票晨报 - {{ report_date }}</h1>

{% for stock in stocks %}
<div class="stock-section">
  <h2>{{ stock.name }} ({{ stock.code }})</h2>

  <!-- 昨日行情 -->
  <div class="yesterday-data">
    <p>收盘价：{{ stock.yesterday.close }} ({{ stock.yesterday.change_percent }}%)</p>
    <p>成交量：{{ stock.yesterday.volume }} 手</p>
  </div>

  <!-- 技术指标 -->
  <div class="indicators">
    <p>MACD：{{ stock.indicators.MACD.signal }}</p>
    <p>KDJ：K={{ stock.indicators.KDJ.K }}, D={{ stock.indicators.KDJ.D }}</p>
  </div>

  <!-- AI分析 -->
  <div class="ai-analysis">
    <p>综述：{{ stock.ai_summary }}</p>
    <p>建议：{{ stock.ai_suggestion }}</p>
  </div>

  <!-- 新闻 -->
  <div class="news">
    {% for news in stock.news %}
    <p>{{ loop.index }}. [{{ news.source }}] {{ news.title }}</p>
    {% endfor %}
  </div>
</div>
{% endfor %}
```

---

## 四、数据模型

### 4.1 发送记录表 (EmailPushRecord)

```python
class EmailPushRecord(Base):
    __tablename__ = "email_push_records"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int]                    # 用户ID
    email: Mapped[str]                      # 接收邮箱
    push_type: Mapped[str]                  # morning/evening
    stock_codes: Mapped[str]                # 推送的股票，逗号分隔
    subject: Mapped[str]                    # 邮件主题
    content: Mapped[str]                    # HTML内容（可选）
    status: Mapped[str]                     # pending/sent/failed
    error_message: Mapped[Optional[str]]    # 错误信息
    sent_at: Mapped[Optional[datetime]]     # 发送时间
    created_at: Mapped[datetime]            # 创建时间
```

### 4.2 新闻表 (StockNews)

```python
class StockNews(Base):
    __tablename__ = "stock_news"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    stock_code: Mapped[str]                 # 股票代码
    title: Mapped[str]                      # 标题
    content: Mapped[Optional[str]]          # 内容
    source: Mapped[str]                     # 来源
    url: Mapped[str]                        # 链接
    publish_time: Mapped[datetime]          # 发布时间
    news_type: Mapped[str]                  # news/announcement/research
    sentiment: Mapped[str]                  # positive/negative/neutral
```

---

## 五、错误处理

### 5.1 邮件发送失败
- 重试3次（指数退避）
- 记录失败原因
- 通知用户（可选）

### 5.2 新闻获取失败
- 使用缓存数据
- 降级到备用数据源
- 记录警告日志

### 5.3 数据同步失败
- 使用上次成功数据
- 标记数据为 stale
- 手动触发重试

---

## 六、性能优化

### 6.1 并发处理
- 使用 asyncio 并发发送邮件
- 限制并发数（避免SMTP限制）
- 批量生成报告

### 6.2 缓存策略
- 新闻缓存1小时
- AI分析缓存1天
- 股票数据缓存实时

### 6.3 资源限制
- 每用户最多10只股票
- 每邮件新闻最多5条
- 邮件大小限制2MB

---

## 七、安全考虑

### 7.1 邮箱安全
- 使用授权码（非登录密码）
- SMTP TLS加密
- 密码不存储在代码中（环境变量）

### 7.2 数据安全
- 不发送敏感信息
- 邮件内容不包含用户ID
- 使用HTTPS链接

### 7.3 防滥用
- 频率限制（每用户每天1封）
- 发送记录审计
- 异常检测（大量失败）

---

## 八、测试策略

### 8.1 单元测试
- 邮件发送测试（使用mock SMTP）
- 模板渲染测试
- 新闻获取测试

### 8.2 集成测试
- 完整推送流程测试
- 数据库操作测试
- 定时任务触发测试

### 8.3 手动测试
- 使用真实邮箱测试
- 不同邮箱提供商测试
- 邮件客户端兼容性测试

---

## 九、部署配置

### 9.1 环境变量
```bash
# 邮件配置
SMTP_HOST=smtp.qq.com
SMTP_PORT=587
SMTP_USER=your_qq@qq.com
SMTP_PASSWORD=your_authorization_code
EMAIL_FROM_NAME=股票晨报

# 定时任务
ENABLE_SCHEDULER=true
MORNING_REPORT_TIME=09:30
EVENING_REPORT_TIME=17:00
```

### 9.2 Docker 配置
- 确保时区正确（Asia/Shanghai）
- 持久化日志
- 健康检查

---

## 十、任务清单

### 10.1 后端开发
- [ ] 3.1 邮件发送服务 (email_sender.py)
- [ ] 3.2 晨报生成器 (report_generator.py)
- [ ] 3.3 新闻获取 (news_fetcher.py)
- [ ] 3.4 定时任务配置 (scheduler.py)
- [ ] 3.5 邮件模板优化

### 10.2 数据库
- [ ] 新闻表创建
- [ ] 发送记录表创建
- [ ] 数据库迁移脚本

### 10.3 测试
- [ ] 邮件发送单元测试
- [ ] 晨报生成测试
- [ ] 完整流程测试

### 10.4 文档
- [ ] 邮箱配置指南
- [ ] 故障排查手册

---

## 十一、参考资源

- **aiosmtplib**: https://aiosmtplib.readthedocs.io/
- **APScheduler**: https://apscheduler.readthedocs.io/
- **Jinja2**: https://jinja.palletsprojects.com/
- **AKShare 新闻**: https://www.akshare.xyz/data/stock/stock.html#id38

---

*设计日期: 2026-07-27*
*版本: v1.0*
