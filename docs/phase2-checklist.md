# Phase 2 自检清单

**状态**: ⬜ 待执行（代码已编写，待验证）

---

## 2.1 技术指标计算检查

### TA-Lib 安装检查
```bash
python3 -c "import talib; print('TA-Lib 版本:', talib.__version__)"
```
- [ ] TA-Lib 安装成功
- [ ] 能导入 talib 模块

### 指标计算单元测试
```bash
python3 -c "
import sys
sys.path.insert(0, 'backend')
import numpy as np
from app.core.analysis.indicators import IndicatorCalculator

# 生成测试数据
df = ... # 创建测试 DataFrame
result = IndicatorCalculator.calculate_all(df)
print('MA5:', result.ma.ma5)
print('MACD 信号:', result.macd.signal)
"
```
- [ ] MA 指标计算正确
- [ ] MACD 指标计算正确
- [ ] KDJ 指标计算正确
- [ ] RSI 指标计算正确
- [ ] BOLL 指标计算正确
- [ ] 趋势分析计算正确

### 结果验证
- [ ] 指标数值在合理范围内
- [ ] 信号判断逻辑正确
- [ ] 支撑压力位计算正确

---

## 2.2 AKShare 数据获取检查

### 股票列表获取
```bash
python3 -c "
import sys
sys.path.insert(0, 'backend')
from app.core.data.akshare_client import AKShareClient

client = AKShareClient()
df = client.get_stock_list()
print(f'✓ 获取到 {len(df)} 只股票')
print(df.head())
"
```
- [ ] 能获取股票列表
- [ ] 数据包含 code 和 name
- [ ] 数据格式正确

### 日K线数据获取
```bash
python3 -c "
from app.core.data.akshare_client import AKShareClient

client = AKShareClient()
df = client.get_daily_data('600519', limit=30)
print(f'✓ 获取到 {len(df)} 条K线数据')
print(df.columns.tolist())
print(df.head())
"
```
- [ ] 能获取日K线数据
- [ ] 包含 OHLCV 字段
- [ ] 数据按日期排序
- [ ] 数据量符合预期

### 实时行情获取
```bash
python3 -c "
from app.core.data.akshare_client import AKShareClient

client = AKShareClient()
quote = client.get_realtime_quote('600519')
print(f'✓ 实时行情: {quote}')
"
```
- [ ] 能获取实时行情
- [ ] 包含价格、涨跌幅等字段

### 新闻获取
```bash
python3 -c "
from app.core.data.akshare_client import AKShareClient

client = AKShareClient()
news = client.get_stock_news('600519', limit=5)
print(f'✓ 获取到 {len(news)} 条新闻')
for n in news[:2]:
    print(f'  - {n[\"title\"]}')
"
```
- [ ] 能获取股票新闻
- [ ] 包含标题和来源

---

## 2.3 AI 分析模块检查

### 模板分析（无模型时）
```bash
python3 -c "
import sys
sys.path.insert(0, 'backend')
from app.core.ai.analysis_generator import AIAnalysisGenerator
from app.core.analysis.indicators import IndicatorResult, MAData, MACDData, KDJData, RSIData, BOLLData

gen = AIAnalysisGenerator()

# 创建测试指标数据
indicators = IndicatorResult(
    ma=MAData(ma5=100, ma10=95, ma20=90),
    macd=MACDData(dif=1.5, dea=0.5, bar=1.0, signal='golden_cross'),
    kdj=KDJData(k=60, d=50, j=80, signal='neutral'),
    rsi=RSIData(rsi6=55, rsi12=50, rsi24=45, signal='neutral'),
    boll=BOLLData(up=110, mid=100, low=90, position='middle'),
)

trend_data = {
    'short_term': 'UP',
    'medium_term': 'UP',
    'strength': 75,
    'support_levels': [90, 85],
    'resistance_levels': [110, 115],
}

analysis = gen._generate_template_analysis(
    '600519', '贵州茅台', indicators, trend_data
)
print('✓ 模板分析生成成功')
print(f'  综述: {analysis[\"summary\"]}')
print(f'  建议: {analysis[\"suggestion\"]}')
print(f'  风险: {analysis[\"risk_warning\"]}')
"
```
- [ ] 模板分析能正常生成
- [ ] 建议逻辑正确（买入/卖出/观望）
- [ ] 关键价位提取正确

### 内部模型接口（可选）
```bash
# 如果配置了 INTERNAL_MODEL_URL
python3 -c "
from app.core.ai.analysis_generator import ai_generator
import asyncio

async def test():
    result = await ai_generator.generate_analysis(...)
    print(result)

asyncio.run(test())
"
```
- [ ] 能调用内部模型（如有配置）
- [ ] 响应解析正确
- [ ] 失败时能降级到模板

---

## 2.4 数据同步服务检查

### 数据库连接
```bash
# 确保数据库已启动
docker-compose ps
# 或
brew services list | grep postgresql
```
- [ ] PostgreSQL 运行正常
- [ ] Redis 运行正常

### 初始化数据库
```bash
cd /Users/zhaotianze/pythonProjects/cc_test
python3 scripts/init_db.py
```
- [ ] 数据库创建成功
- [ ] 表结构创建成功
- [ ] 股票列表导入成功

### 同步单只股票数据
```bash
python3 -c "
import asyncio
import sys
sys.path.insert(0, 'backend')
from app.db.connection import AsyncSessionLocal
from app.core.data.sync_service import DataSyncService

async def test():
    async with AsyncSessionLocal() as db:
        service = DataSyncService(db)
        # 同步日K数据
        count = await service.sync_daily_data('600519', days=30)
        print(f'✓ 同步了 {count} 条日K数据')

        # 计算指标
        result = await service.calculate_and_save_indicators('600519')
        print(f'✓ 指标计算: {\"成功\" if result else \"失败\"}')

asyncio.run(test())
"
```
- [ ] 能获取并保存日K数据
- [ ] 数据格式正确
- [ ] 能计算并保存技术指标
- [ ] 数据库中可查看到数据

### 验证数据库数据
```bash
# 连接到数据库查看
psql -U postgres -d stock_db -c "SELECT * FROM stock_daily_data WHERE stock_code='600519' LIMIT 5;"
psql -U postgres -d stock_db -c "SELECT * FROM stock_indicators WHERE stock_code='600519' ORDER BY trade_date DESC LIMIT 1;"
```
- [ ] 日K数据表有数据
- [ ] 指标表有数据
- [ ] 数据字段正确

---

## 2.5 API 接口检查

### 启动服务
```bash
# 启动后端服务
uvicorn backend.app.main:app --reload --port 8000

# 检查健康接口
curl http://localhost:8000/health
```
- [ ] 服务启动成功
- [ ] 健康接口返回正常

### 测试股票接口
```bash
# 股票列表
curl "http://localhost:8000/api/v1/stocks?page=1&size=5"

# 股票详情
curl "http://localhost:8000/api/v1/stocks/600519"

# K线数据
curl "http://localhost:8000/api/v1/stocks/600519/kline?limit=30"
```
- [ ] 股票列表接口正常
- [ ] 股票详情接口正常
- [ ] K线数据接口正常
- [ ] 返回数据格式正确

### 测试分析接口
```bash
# 技术指标
curl "http://localhost:8000/api/v1/analysis/600519/indicators"

# 趋势分析
curl "http://localhost:8000/api/v1/analysis/600519/trend"

# AI分析
curl "http://localhost:8000/api/v1/analysis/600519/ai-summary"

# 完整报告
curl "http://localhost:8000/api/v1/analysis/600519/report"
```
- [ ] 技术指标接口正常
- [ ] 趋势分析接口正常
- [ ] AI分析接口正常
- [ ] 完整报告接口正常
- [ ] HTTP 状态码都是 200

---

## 2.6 前端页面检查

### 安装前端依赖
```bash
cd frontend
npm install
```
- [ ] 依赖安装成功
- [ ] 无报错

### 启动前端开发服务器
```bash
npm run dev
```
- [ ] 服务启动成功
- [ ] 默认端口 5173 可访问

### 页面功能检查

#### 首页
- [ ] 首页能正常打开
- [ ] 导航链接可点击
- [ ] 样式显示正常

#### 股票列表页
- [ ] 能加载股票列表
- [ ] 搜索功能正常
- [ ] 分页功能正常
- [ ] 点击股票进入分析页

#### 股票分析页（重点）
- [ ] 能加载股票详情
- [ ] K线图正常渲染
- [ ] 技术指标显示正确
- [ ] AI分析显示正常
- [ ] 日/周/月线切换正常
- [ ] 关注按钮可用

#### 订阅管理页
- [ ] 能显示订阅列表
- [ ] 能调整推送时间
- [ ] 能启用/禁用推送
- [ ] 能取消订阅

---

## 2.7 综合功能检查

### 完整流程测试
1. [ ] 打开股票列表页
2. [ ] 搜索并点击一只股票
3. [ ] 查看K线图和技术指标
4. [ ] 点击关注按钮
5. [ ] 进入订阅管理页
6. [ ] 确认股票已在订阅列表

### 数据一致性检查
- [ ] API 返回的数据与数据库一致
- [ ] 前端显示的数据与 API 返回一致
- [ ] 指标计算结果正确

---

## 自检结果记录

### 执行情况
| 检查项 | 状态 | 备注 |
|--------|------|------|
| TA-Lib 安装 | ⬜ | 待执行 |
| 指标计算测试 | ⬜ | 待执行 |
| AKShare 数据获取 | ⬜ | 待执行 |
| 数据库初始化 | ⬜ | 待执行 |
| 数据同步测试 | ⬜ | 待执行 |
| API 接口测试 | ⬜ | 待执行 |
| 前端页面测试 | ⬜ | 待执行 |
| 综合流程测试 | ⬜ | 待执行 |

### 发现的问题
- 问题1: ...
- 问题2: ...

### 修复记录
- 修复1: ...

### 最终结论
- [ ] 所有检查项通过
- [ ] Phase 2 可以进入下一阶段

**自检日期**: ____
**执行人**: ____
