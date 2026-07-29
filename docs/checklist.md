# 项目阶段自检清单

每个 Phase 完成后，必须进行自检，确保所有检查项通过后再进入下一阶段。

---

## Phase 1: 基础框架搭建 ✅

### 1.1 环境检查
- [ ] Python 3.11+ 已安装
- [ ] PostgreSQL 14+ 已安装并运行
- [ ] Redis 6+ 已安装并运行
- [ ] Node.js 18+ 已安装（前端需要）

### 1.2 依赖安装
```bash
# 后端依赖
pip install -r requirements.txt

# 检查关键包
python -c "import fastapi, sqlalchemy, akshare, pandas; print('✓ 核心包安装成功')"
```

### 1.3 配置检查
- [ ] `.env` 文件已创建（从 `.env.example` 复制）
- [ ] 数据库连接配置正确
- [ ] Redis 连接配置正确

### 1.4 数据库检查
```bash
# 启动数据库服务
brew services start postgresql@14
brew services start redis

# 或使用 Docker
docker-compose up -d

# 测试连接
python scripts/init_db.py
```

**预期结果**: 数据库和表创建成功，无报错

### 1.5 API 服务检查
```bash
# 启动服务
uvicorn backend.app.main:app --reload

# 测试接口
curl http://localhost:8000/health
curl http://localhost:8000/docs
```

**预期结果**:
- [ ] 健康检查返回 `{"status": "healthy"}`
- [ ] Swagger 文档页面可访问
- [ ] 无启动错误

### 1.6 代码质量检查
```bash
# 代码格式化
black backend/ --check

# 类型检查
mypy backend/ --ignore-missing-imports
```

**预期结果**: 无格式错误，类型检查通过

### 1.7 自检结果
- [ ] 所有检查项通过
- [ ] 可以正常启动服务
- [ ] API 文档可访问

**状态**: ✅ 通过 / ❌ 未通过

---

## Phase 2: 股票数据分析系统

### 2.1 AKShare 数据获取
```bash
# 测试数据获取
python -c "
from backend.app.core.data.akshare_client import AKShareClient
c = AKShareClient()
df = c.get_daily_data('600519', limit=5)
print(f'✓ 获取数据成功: {len(df)} 条')
print(df.head())
"
```

**检查项**:
- [ ] 能获取股票列表
- [ ] 能获取日K线数据
- [ ] 能获取实时行情
- [ ] 能获取股票新闻

### 2.2 技术指标计算
```bash
# 测试指标计算
python -c "
import pandas as pd
import talib
import numpy as np

# 生成测试数据
close = np.random.random(100) * 100
ma5 = talib.MA(close, timeperiod=5)
macd, macdsignal, macdhist = talib.MACD(close)

print('✓ TA-Lib 安装成功')
print(f'MA5: {ma5[-1]:.2f}')
print(f'MACD: {macd[-1]:.2f}')
"
```

**检查项**:
- [ ] TA-Lib 安装成功
- [ ] MA 指标计算正确
- [ ] MACD 指标计算正确
- [ ] KDJ 指标计算正确
- [ ] RSI 指标计算正确
- [ ] BOLL 指标计算正确

### 2.3 数据存储检查
```bash
# 测试数据写入
python -c "
import asyncio
from backend.app.db.connection import AsyncSessionLocal
from backend.app.models.stock import StockDailyData

async def test():
    async with AsyncSessionLocal() as db:
        # 查询测试
        result = await db.execute(select(StockDailyData).limit(1))
        data = result.scalar_one_or_none()
        print(f'✓ 数据库连接正常')

asyncio.run(test())
"
```

**检查项**:
- [ ] 日K数据能写入数据库
- [ ] 技术指标能写入数据库
- [ ] 数据查询正常

### 2.4 API 接口测试
```bash
# 测试股票列表接口
curl "http://localhost:8000/api/v1/stocks?page=1&size=10"

# 测试股票详情接口
curl "http://localhost:8000/api/v1/stocks/600519"

# 测试K线数据接口
curl "http://localhost:8000/api/v1/stocks/600519/kline?limit=30"

# 测试技术指标接口
curl "http://localhost:8000/api/v1/analysis/600519/indicators"

# 测试趋势分析接口
curl "http://localhost:8000/api/v1/analysis/600519/trend"
```

**预期结果**:
- [ ] 所有接口返回 JSON 格式数据
- [ ] HTTP 状态码为 200
- [ ] 数据格式符合 schema 定义

### 2.5 AI 分析接口（公司内部模型）
```bash
# 测试 AI 分析
python -c "
import asyncio
from backend.app.services.analysis_service import AnalysisService
from backend.app.db.connection import AsyncSessionLocal

async def test():
    async with AsyncSessionLocal() as db:
        service = AnalysisService(db)
        result = await service.get_ai_analysis('600519')
        print(f'✓ AI 分析生成成功')
        print(f'摘要: {result.summary}')

asyncio.run(test())
"
```

**检查项**:
- [ ] 能调用内部模型接口
- [ ] 返回格式正确
- [ ] 有缓存机制

### 2.6 前端 K 线图
```bash
cd frontend
npm install
npm run dev
```

**检查项**:
- [ ] 前端页面能正常打开
- [ ] K 线图组件能显示
- [ ] 技术指标能叠加显示
- [ ] 图表可交互（缩放、十字光标）

### 2.7 性能检查
- [ ] 查询 100 条 K 线数据 < 100ms
- [ ] 计算指标 < 200ms
- [ ] AI 分析有缓存时 < 50ms

### 2.8 自检结果
- [ ] 所有检查项通过
- [ ] 数据获取正常
- [ ] 指标计算正确
- [ ] API 接口可用

**状态**: ⬜ 待检查

---

## Phase 3: 邮件推送系统

### 3.1 邮箱配置检查
- [ ] `.env` 中 SMTP 配置正确
- [ ] 邮箱授权码已获取
- [ ] 发件人邮箱已验证

### 3.2 邮件发送测试
```bash
# 测试邮件发送
python scripts/test_email.py --stock 600519 --email your@qq.com
```

**检查项**:
- [ ] 能成功连接到 SMTP 服务器
- [ ] 能发送 HTML 邮件
- [ ] 能发送纯文本邮件
- [ ] 邮件内容格式正确
- [ ] 邮件能在收件箱正常显示

### 3.3 邮件模板检查
- [ ] HTML 模板渲染正确
- [ ] 纯文本模板渲染正确
- [ ] 邮件内容包含：行情、指标、AI分析、新闻
- [ ] 邮件主题格式正确

### 3.4 订阅管理测试
```bash
# 添加订阅
curl -X POST http://localhost:8000/api/v1/subscriptions \
  -H "Content-Type: application/json" \
  -d '{"stock_code": "600519", "push_enabled": true}'

# 查询订阅列表
curl http://localhost:8000/api/v1/subscriptions

# 更新订阅设置
curl -X PUT http://localhost:8000/api/v1/subscriptions/1 \
  -H "Content-Type: application/json" \
  -d '{"push_time": "09:30"}'
```

**检查项**:
- [ ] 能添加订阅
- [ ] 能查询订阅列表
- [ ] 能更新订阅设置
- [ ] 能取消订阅
- [ ] 订阅数量限制生效（最多10只）

### 3.5 定时任务检查
```bash
# 检查定时任务配置
python -c "
from backend.scheduler import scheduler
print('✓ 定时任务配置正常')
print(f'任务列表: {scheduler.get_jobs()}')
"
```

**检查项**:
- [ ] APScheduler 配置正确
- [ ] 定时任务能正常注册
- [ ] 每日9:30任务触发
- [ ] 节假日过滤生效（A股交易日判断）

### 3.6 新闻爬虫检查
```bash
# 测试新闻获取
python -c "
from backend.app.core.data.akshare_client import AKShareClient
c = AKShareClient()
news = c.get_stock_news('600519', limit=5)
print(f'✓ 获取新闻成功: {len(news)} 条')
for n in news[:2]:
    print(f'  - {n[\"title\"]}')
"
```

**检查项**:
- [ ] 能获取股票新闻
- [ ] 新闻去重正常
- [ ] 新闻入库正常

### 3.7 晨报生成测试
```bash
# 手动触发晨报生成
python -c "
import asyncio
from backend.app.core.notifications.report_generator import ReportGenerator
from backend.app.db.connection import AsyncSessionLocal

async def test():
    async with AsyncSessionLocal() as db:
        generator = ReportGenerator(db)
        report = await generator.generate_report(1, '600519')
        print(f'✓ 晨报生成成功')
        print(f'股票: {report[\"stock\"][\"name\"]}')

asyncio.run(test())
"
```

**检查项**:
- [ ] 能生成完整晨报
- [ ] 数据整合正确
- [ ] 模板渲染正常

### 3.8 邮件发送日志
- [ ] 发送记录写入数据库
- [ ] 失败重试机制生效
- [ ] 可以查询发送历史

### 3.9 自检结果
- [ ] 所有检查项通过
- [ ] 邮件发送正常
- [ ] 定时任务工作
- [ ] 晨报内容完整

**状态**: ⬜ 待检查

---

## Phase 4: 用户系统与完善

### 4.1 用户认证测试
```bash
# 注册
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "123456", "nickname": "测试用户"}'

# 登录
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "123456"}'
```

**检查项**:
- [ ] 能正常注册
- [ ] 能正常登录
- [ ] 密码加密存储
- [ ] Token 生成正确

### 4.2 前端页面检查
- [ ] 登录/注册页面正常
- [ ] 股票列表页面正常
- [ ] 股票分析页面正常
- [ ] 订阅管理页面正常
- [ ] 个人中心页面正常

### 4.3 功能集成测试
- [ ] 登录后才能查看股票数据
- [ ] 登录后才能订阅股票
- [ ] 未登录重定向到登录页
- [ ] 能修改个人信息
- [ ] 能修改邮箱设置

### 4.4 性能优化检查
- [ ] Redis 缓存生效
- [ ] 数据库查询优化（< 100ms）
- [ ] 静态资源压缩
- [ ] 前端懒加载

### 4.5 测试覆盖
```bash
# 运行测试
pytest backend/tests/ --cov=backend --cov-report=html

# 检查覆盖率
coverage report
```

**检查项**:
- [ ] 单元测试覆盖率 > 80%
- [ ] 核心功能有测试
- [ ] 测试全部通过

### 4.6 部署准备
- [ ] Dockerfile 构建成功
- [ ] docker-compose 启动正常
- [ ] 环境变量配置完整
- [ ] 日志配置正确

### 4.7 文档完善
- [ ] API 文档完整
- [ ] 部署文档完整
- [ ] 使用说明完整
- [ ] README 更新

### 4.8 自检结果
- [ ] 所有检查项通过
- [ ] 系统可正常使用
- [ ] 测试全部通过
- [ ] 文档完整

**状态**: ⬜ 待检查

---

## 最终验收检查

### 功能验收
- [ ] 能搜索并查看股票
- [ ] 能查看技术指标和K线图
- [ ] 能查看AI分析说明
- [ ] 能订阅股票（最多10只）
- [ ] 能收到每日邮件晨报
- [ ] 邮件内容完整（行情+指标+分析+新闻）

### 性能验收
- [ ] 页面加载 < 3秒
- [ ] 数据查询 < 1秒
- [ ] 邮件发送成功率高

### 稳定性验收
- [ ] 服务连续运行24小时无崩溃
- [ ] 定时任务按时触发
- [ ] 数据同步正常

### 安全验收
- [ ] 密码加密存储
- [ ] API 有认证保护
- [ ] 敏感信息不泄露

---

## 自检使用说明

### 1. 每个 Phase 完成后
1. 运行该 Phase 的所有自检命令
2. 检查所有检查项是否通过
3. 如有失败，修复后再继续
4. 更新 Checklist 中的状态

### 2. 自检脚本（推荐创建）
可以创建一个自动化的自检脚本：

```bash
# scripts/phase1_check.sh
echo "=== Phase 1 自检 ==="

echo "1. 测试数据库连接..."
python scripts/init_db.py || exit 1

echo "2. 测试服务启动..."
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 &
sleep 3
curl -s http://localhost:8000/health || exit 1
kill %1

echo "3. 代码质量检查..."
black backend/ --check || exit 1

echo "✅ Phase 1 自检通过！"
```

### 3. 自检记录
每次自检后，在 `docs/self-check-log.md` 中记录：
- 自检日期
- 通过的检查项
- 失败的检查项及修复方法
- 下一步计划
