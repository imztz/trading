# 股票数据分析平台 - 开发任务清单

> 基于 plan.md v3.0 版本，覆盖资金流向、板块热点、事件催化、板块共振、量价配合、策略回测六大深度分析模块

---

## 📊 项目总览

```
┌─────────────────────────────────────────────────────────────────┐
│                        开发阶段规划                               │
├─────────────┬───────────────────────────────────────────────────┤
│  Phase 1    │  基础框架搭建 (Week 1-2)                          │
│  Phase 2    │  深度分析系统 - 核心模块 (Week 3-7)                │
│  Phase 3    │  邮件推送与事件系统 (Week 8-9)                     │
│  Phase 4    │  用户系统与完善 (Week 10-11)                       │
│  Phase 5    │  策略回测系统 (Week 12-14)                         │
└─────────────┴───────────────────────────────────────────────────┘
```

---

## Phase 1: 基础框架搭建（第1-2周）

### 1.1 项目初始化
- [x] 1.1.1 创建项目目录结构
- [x] 1.1.2 初始化 Git 仓库，配置 .gitignore
- [x] 1.1.3 创建 Python 虚拟环境，生成 requirements.txt
- [x] 1.1.4 配置 Docker 和 docker-compose.yml
- [x] 1.1.5 创建 .env.example 环境变量模板

### 1.2 后端基础框架
- [x] 1.2.1 初始化 FastAPI 项目
- [x] 1.2.2 创建 main.py 入口，配置 CORS
- [x] 1.2.3 设计配置管理系统（pydantic-settings）
- [x] 1.2.4 配置日志系统和异常处理
- [x] 1.2.5 创建 API 路由结构

### 1.3 数据库设计（基础模型）
- [x] 1.3.1 设计数据库表结构（用户、股票、订阅）
- [x] 1.3.2 配置 PostgreSQL 连接（SQLAlchemy async）
- [x] 1.3.3 配置 Redis 连接
- [x] 1.3.4 创建数据模型（User, Stock, Subscription）
- [x] 1.3.5 配置 Alembic 迁移工具
- [x] 1.3.6 创建初始迁移脚本

### 1.4 定时任务配置
- [x] 1.4.1 安装 APScheduler 库
- [x] 1.4.2 配置异步任务调度器
- [x] 1.4.3 配置定时任务（每日9:30推送）

### 1.5 前端基础框架
- [x] 1.5.1 初始化 Vue3 + Vite 项目
- [x] 1.5.2 配置 Element Plus UI 库
- [x] 1.5.3 配置 Vue Router 和 Pinia
- [x] 1.5.4 配置 Axios HTTP 客户端
- [x] 1.5.5 创建基础布局组件

### 1.6 数据获取层（基础）
- [x] 1.6.1 安装并测试 AKShare
- [x] 1.6.2 封装 AKShare 客户端类
- [x] 1.6.3 实现股票基础信息获取
- [x] 1.6.4 实现历史K线数据获取
- [x] 1.6.5 实现实时行情数据获取
- [x] 1.6.6 添加异常处理和缓存

**📅 Phase 1 里程碑**: 基础框架可用，API可访问，数据库连接正常

---

## Phase 2: 深度分析系统 - 核心模块（第3-7周）

### 2.1 股票数据服务
- [ ] 2.1.1 创建 StockService 服务类
- [ ] 2.1.2 实现股票列表查询接口（分页、搜索）
- [ ] 2.1.3 实现股票详情查询接口
- [ ] 2.1.4 实现股票数据同步任务

### 2.2 技术指标计算（基础）
- [ ] 2.2.1 安装 TA-Lib 库
- [ ] 2.2.2 封装 TA-Lib 指标计算类
- [ ] 2.2.3 实现 MA 指标（5, 10, 20, 60）
- [ ] 2.2.4 实现 MACD 指标
- [ ] 2.2.5 实现 KDJ 指标
- [ ] 2.2.6 实现 RSI 指标
- [ ] 2.2.7 实现 BOLL 指标
- [ ] 2.2.8 创建指标计算缓存

### 2.3 🔥 资金流向分析模块（Week 3-4）
- [x] 2.3.1 封装 AKShare 资金流数据接口
- [x] 2.3.2 实现个股资金流向获取（主力/散户/大单/中单/小单）
- [x] 2.3.3 实现板块资金流向获取（行业板块、概念板块）
- [x] 2.3.4 实现资金流向趋势计算（1日/3日/5日/10日/20日）
- [x] 2.3.5 实现资金强度计算与排名
- [x] 2.3.6 创建资金流向数据模型（CapitalFlow）
- [x] 2.3.7 创建资金流向数据缓存机制
- [x] 2.3.8 开发 `/api/v1/capital-flow` 查询接口
- [x] 2.3.9 开发资金流向可视化组件（CapitalFlowChart.vue）

### 2.4 🔥 板块热点分析模块（Week 4-5）
- [x] 2.4.1 获取板块成分股数据
- [x] 2.4.2 计算板块涨幅、换手率、量比
- [x] 2.4.3 实现板块热度评分算法
- [x] 2.4.4 识别连涨板块与资金持续流入板块
- [x] 2.4.5 实现板块轮动检测算法
- [x] 2.4.6 创建板块数据模型（Sector, SectorDaily, SectorFlow）
- [x] 2.4.7 开发 `/api/v1/sectors` 板块查询接口
- [x] 2.4.8 开发板块热力图展示组件（SectorHeatmap.vue）
- [x] 2.4.9 实现领涨领跌板块排行榜（SectorRanking.vue）

### 2.5 🔥 事件催化分析模块（Week 5-6）
- [x] 2.5.1 设计事件数据结构（政策/地缘政治/行业/公司）
- [x] 2.5.2 实现政策事件爬虫与解析
- [x] 2.5.3 实现国际新闻事件跟踪（地缘冲突等）
- [x] 2.5.4 构建事件-板块关联图谱
- [x] 2.5.5 实现事件影响强度评估算法
- [x] 2.5.6 创建事件数据模型（Event）
- [x] 2.5.7 开发 `/api/v1/events` 事件查询接口
- [x] 2.5.8 开发事件时间线与提醒功能（EventTimeline.vue）
- [x] 2.5.9 实现历史类似事件匹配功能

### 2.6 🔥 板块共振分析模块（Week 6）
- [x] 2.6.1 计算板块间价格相关系数矩阵
- [x] 2.6.2 计算板块间资金流向相关性
- [x] 2.6.3 实现板块共振检测算法
- [x] 2.6.4 识别龙头板块与跟风板块
- [x] 2.6.5 分析产业链上下游联动关系
- [x] 2.6.6 开发 `/api/v1/sectors/resonance` 共振查询接口
- [x] 2.6.7 开发板块共振可视化（网络图 ResonanceNetwork.vue）
- [x] 2.6.8 实现板块集群检测

### 2.7 🔥 量价配合分析模块（Week 6-7）
- [x] 2.7.1 实现量价关系识别（量价齐升、背离等）
- [x] 2.7.2 实现顶部/底部背离检测算法
- [x] 2.7.3 计算筹码分布与集中度
- [x] 2.7.4 识别主力成本区与获利盘
- [x] 2.7.5 验证支撑/压力位成交量
- [x] 2.7.6 识别涨停/跌停量能特征
- [x] 2.7.7 开发 `/api/v1/volume-price` 量价分析接口
- [x] 2.7.8 开发量价分析图表组件（VolumePriceAnalysis.vue）

### 2.8 策略回测系统（新增）
- [x] 2.8.1 设计策略基类与接口
- [x] 2.8.2 实现均线策略（金叉买入/死叉卖出）
- [x] 2.8.3 实现突破策略（突破前高/均线）
- [x] 2.8.4 实现资金流向策略（主力持续流入买入）
- [x] 2.8.5 计算回测绩效指标（收益率、回撤、夏普比率、胜率等）
- [x] 2.8.6 生成回测报告（收益曲线、交易记录）
- [x] 2.8.7 开发策略回测可视化界面

### 2.9 趋势分析（增强）
- [x] 2.9.1 实现短期趋势分析（5-10日）
- [x] 2.9.2 实现中期趋势分析（20-60日）
- [x] 2.9.3 实现支撑位/压力位计算（结合成交量验证）
- [x] 2.9.4 创建综合趋势评分（技术面+资金面+板块面）
- [x] 2.9.5 创建趋势分析服务

### 2.10 前端数据可视化（增强）
- [x] 2.10.1 集成 ECharts 图表库
- [x] 2.10.2 实现股票K线图组件
- [x] 2.10.3 实现技术指标叠加显示
- [x] 2.10.4 实现指标独立图表
- [x] 2.10.5 创建股票分析页面（StockAnalysis.vue）
- [x] 2.10.6 创建板块分析页面（SectorAnalysis.vue）
- [x] 2.10.7 创建资金流向页面（CapitalFlow.vue）
- [x] 2.10.8 创建事件监控页面（EventMonitor.vue）
- [x] 2.10.9 创建策略回测页面（Backtest.vue）
- [x] 2.10.10 实现分析报告展示

**📅 Phase 2 里程碑**: 六大深度分析模块可用，可看K线图、资金流向图、板块热力图

---

## Phase 3: 邮件推送与事件系统（第8-9周）

### 3.1 订阅管理功能
- [x] 3.1.1 设计订阅数据模型（StockSubscription）
- [x] 3.1.2 实现股票订阅接口（添加/删除）
- [x] 3.1.3 实现订阅列表查询接口
- [x] 3.1.4 创建订阅管理前端页面（Subscriptions.vue）

### 3.2 邮件服务集成
- [x] 3.2.1 配置 SMTP 邮件服务（QQ/163）
- [x] 3.2.2 实现邮件发送基础类
- [x] 3.2.3 实现异步邮件发送（asyncio）
- [x] 3.2.4 实现邮件发送日志和重试

### 3.3 邮件模板系统
- [x] 3.3.1 配置 Jinja2 模板引擎
- [x] 3.3.2 设计 HTML 邮件模板（含资金流向/板块热点）
- [x] 3.3.3 设计纯文本邮件模板
- [x] 3.3.4 实现模板渲染服务

### 3.4 晨报内容生成（增强）
- [x] 3.4.1 创建 ReportGenerator 服务
- [x] 3.4.2 实现昨日行情数据获取
- [x] 3.4.3 实现今日开盘数据获取
- [x] 3.4.4 实现技术分析摘要生成
- [x] 3.4.5 实现资金流向分析摘要
- [x] 3.4.6 实现板块热点摘要
- [x] 3.4.7 实现 AI 分析说明生成
- [x] 3.4.8 实现多股票合并报告

### 3.5 新闻数据采集
- [x] 3.5.1 实现股票新闻爬虫
- [x] 3.5.2 实现新闻分类和清洗
- [x] 3.5.3 实现新闻热度评分
- [x] 3.5.4 配置新闻定时更新任务

### 3.6 定时推送任务
- [x] 3.6.1 配置 APScheduler 定时任务（9:30）
- [x] 3.6.2 实现批量邮件分发逻辑
- [x] 3.6.3 实现推送任务异常处理
- [x] 3.6.4 配置节假日过滤（A股交易日判断）

**📅 Phase 3 里程碑**: 邮件推送可用，每日自动收报，包含资金流向和板块分析

---

## Phase 4: 用户系统与完善（第10-11周）

### 4.1 用户认证
- [x] 4.1.1 实现用户注册接口
- [x] 4.1.2 实现用户登录接口（JWT）
- [x] 4.1.3 实现密码重置功能
- [x] 4.1.4 实现用户权限管理

### 4.2 用户界面
- [x] 4.2.1 创建登录/注册页面
- [x] 4.2.2 创建个人中心页面
- [x] 4.2.3 实现用户资料管理
- [x] 4.2.4 创建事件监控页面（EventMonitor.vue）

### 4.3 性能优化
- [x] 4.3.1 实现 Redis 缓存策略
- [x] 4.3.2 实现数据库查询优化
- [x] 4.3.3 实现 API 响应缓存
- [x] 4.3.4 实现 WebSocket 实时数据推送（资金流向）

### 4.4 测试与部署准备
- [x] 4.4.1 编写单元测试（42个测试用例）
- [x] 4.4.2 编写集成测试（full_system_test.py）
- [x] 4.4.3 编写 Dockerfile 生产版本
- [x] 4.4.4 配置 Nginx 反向代理

**📅 Phase 4 里程碑**: 完整用户系统，系统性能优化，测试覆盖达标

---

## Phase 5: 策略回测系统（第12-14周）

### 5.1 回测引擎搭建
- [x] 5.1.1 调研回测框架（Backtrader vs Zipline vs 自研）
- [x] 5.1.2 集成选定的回测框架
- [x] 5.1.3 设计回测引擎核心类（BacktestEngine）
- [x] 5.1.4 实现数据喂送系统（Data Feed）
- [x] 5.1.5 实现交易执行模拟（含滑点、手续费）

### 5.2 策略基类与框架
- [x] 5.2.1 设计策略基类（BaseStrategy）
- [x] 5.2.2 实现策略参数配置系统
- [x] 5.2.3 实现策略信号生成框架
- [x] 5.2.4 实现仓位管理模块
- [x] 5.2.5 实现风控模块（止损/止盈）

### 5.3 预置策略实现
- [x] 5.3.1 实现均线交叉策略（MACrossStrategy）
  - 金叉买入、死叉卖出
  - 支持多组均线参数
- [x] 5.3.2 实现突破策略（BreakoutStrategy）
  - 突破前高买入
  - 突破均线买入
- [x] 5.3.3 实现资金流向策略（CapitalFlowStrategy）
  - 主力持续流入N天买入
  - 资金强度突破阈值买入
- [x] 5.3.4 实现事件驱动策略（EventDrivenStrategy）
  - 政策利好事件买入
  - 事件影响强度过滤
- [x] 5.3.5 实现多因子组合策略（MultiFactorStrategy）
  - 技术面+资金面+板块面综合评分
  - 因子权重配置

### 5.4 绩效指标计算
- [x] 5.4.1 实现基础收益指标（总收益、年化收益）
- [x] 5.4.2 实现风险指标（最大回撤、波动率）
- [x] 5.4.3 实现风险调整收益指标（夏普比率、索提诺比率）
- [x] 5.4.4 实现交易统计指标（胜率、盈亏比、交易次数）
- [x] 5.4.5 实现收益曲线与回撤曲线生成
- [x] 5.4.6 实现月度收益分布统计

### 5.5 回测结果存储
- [x] 5.5.1 创建策略模型（Strategy）
- [x] 5.5.2 创建回测结果模型（BacktestResult）
- [x] 5.5.3 实现回测结果持久化
- [x] 5.5.4 实现交易记录存储
- [x] 5.5.5 实现权益曲线存储

### 5.6 API 接口开发
- [x] 5.6.1 开发 `/api/v1/strategies` 策略管理接口
- [x] 5.6.2 开发 `/api/v1/backtest/run` 执行回测接口
- [x] 5.6.3 开发 `/api/v1/backtest/results` 查询回测结果接口
- [x] 5.6.4 开发 `/api/v1/backtest/compare` 策略对比接口

### 5.7 前端回测界面
- [x] 5.7.1 创建策略回测页面（Backtest.vue）
- [x] 5.7.2 开发策略配置表单组件
- [x] 5.7.3 开发回测结果图表组件（BacktestChart.vue）
- [x] 5.7.4 开发交易记录表格组件（TradeLog.vue）
- [x] 5.7.5 开发策略对比功能界面
- [x] 5.7.6 实现回测报告导出功能

### 5.8 邮件报告增强
- [x] 5.8.1 设计回测报告邮件模板
- [x] 5.8.2 实现策略回测摘要生成
- [x] 5.8.3 实现最佳策略推荐功能

**📅 Phase 5 里程碑**: 策略回测系统可用，支持多策略回测与对比

---

## Phase 6: 最终部署与优化（第15周）

### 6.1 部署准备
- [x] 6.1.1 编写部署脚本
- [x] 6.1.2 配置生产环境环境变量
- [x] 6.1.3 配置日志收集系统
- [x] 6.1.4 配置监控告警系统

### 6.2 文档完善
- [x] 6.2.1 编写 API 接口文档
- [x] 6.2.2 编写用户操作手册
- [x] 6.2.3 编写策略开发指南
- [x] 6.2.4 完善项目 README

### 6.3 最终测试
- [x] 6.3.1 全流程集成测试
- [x] 6.3.2 性能压力测试
- [x] 6.3.3 邮件推送测试
- [x] 6.3.4 回测准确性验证

**📅 Phase 6 里程碑**: 完整系统上线，文档齐全

---

## 📈 关键里程碑时间线

| 里程碑 | 时间 | 交付物 | 核心功能 |
|--------|------|--------|----------|
| Phase 1 完成 | 第2周末 | 基础框架 | API可访问，数据库连接正常 |
| Phase 2 完成 | 第7周末 | 深度分析系统 | 六大分析模块可用，可视化图表 |
| Phase 3 完成 | 第9周末 | 邮件推送 | 每日晨报含资金/板块分析 |
| Phase 4 完成 | 第11周末 | 用户系统 | 完整用户认证，性能优化 |
| Phase 5 完成 | 第14周末 | 策略回测 | 支持多策略回测与对比 |
| Phase 6 完成 | 第15周末 | 正式上线 | 完整系统上线，文档齐全 |

**总计约 15 周（3.5个月）**

---

## 🎯 优先级标注

### 🔴 P0 - 核心功能（必须完成）
- 资金流向分析（个股+板块）
- 板块热点分析
- 基础技术指标
- 邮件推送服务

### 🟠 P1 - 重要功能（建议完成）
- 量价配合分析
- 事件催化分析
- 板块共振分析
- 策略回测系统

### 🟡 P2 - 增强功能（可选）
- WebSocket 实时推送
- 策略优化建议
- 高级可视化效果

---

## 📋 当前状态检查清单

```bash
# 运行此命令检查项目当前状态
python scripts/check_status.py
```

### 已完成 ✅
- [x] 项目目录结构创建
- [x] plan.md v3.0 规划完成
- [x] TODO.md 任务清单创建

### 待开始 ⏳
- [ ] Docker 配置
- [ ] FastAPI 后端初始化
- [ ] 数据库模型创建
- [ ] 前端框架搭建
- [ ] AKShare 数据接入

---

## Phase 7: TradingAgents 机制借鉴与产品升级（新增）

> 目标：以 TradingAgents 多智能体金融交易框架为参考，将当前单一 AI 分析升级为结构化、多角色、可审计、可反思的投资决策辅助流水线。
> 参考文档：`docs/tradingagents_insights_report.md`
> estimated duration: 8-10 周

### 7.1 P0 - 基础加固（Week 1-2）

| 任务 ID | 任务描述 | 目标文件 | 验收标准 |
|---|---|---|---|
| 7.1.1 | 定义 AI 结构化输出 schema | `backend/app/core/ai/schemas.py` | 创建 `TechnicalAnalysisReport`、`RiskAssessment`、`InvestmentRecommendation` 三个 Pydantic 模型；所有字段有中文注释 |
| 7.1.2 | 改造 `analysis_generator.py` 使用 schema | `backend/app/core/ai/analysis_generator.py` | AI 输出能被稳定解析为 schema 对象；保留对旧接口的兼容包装 |
| 7.1.3 | 修复邮件晨报模板字段不匹配 | `backend/app/core/notifications/report_generator.py` + `templates/daily_report.html` | `StockReport` dataclass 字段与模板变量一致；渲染测试通过 |
| 7.1.4 | 接入 AI 分析缓存 | `backend/app/core/ai/analysis_generator.py` + `backend/app/models/ai_analysis_cache.py` | 按 `stock_code + trade_date + model_version` 查询/写入缓存；同一股票同一天只调用一次模型 |
| 7.1.5 | 增加数据不可用异常体系 | `backend/app/core/data/exceptions.py` | 定义 `DataUnavailableError`、`DataVendorError`、`DataStaleError`；AKShare 客户端在数据缺失时抛出 `DataUnavailableError` |
| 7.1.6 | 在 AI 提示词中明确数据不可用规则 | `backend/app/core/ai/prompts.py` | 所有提示词包含“数据不可用时必须输出‘数据不可用’，禁止编造数字” |
| 7.1.7 | 增加投资免责声明 | 所有 AI 输出模板 + 邮件模板 + 前端分析页 | 用户可见“仅供参考，不构成投资建议”；免责声明出现在每份分析报告底部 |

**✅ 7.1 已完成**

**📅 7.1 里程碑**: AI 输出稳定可渲染，邮件晨报正常发送，缓存生效，幻觉入口减少

### 7.2 P1 - 数据层升级与基本面补齐（Week 3-4）

| 任务 ID | 任务描述 | 目标文件 | 验收标准 |
|---|---|---|---|
| 7.2.1 | 建立数据供应商抽象层 | `backend/app/core/data/interface.py` | 定义 `DataVendorRouter`，支持按工具类别选择供应商和链式回退 |
| 7.2.2 | 实现供应商基类与 AKShare 实现 | `backend/app/core/data/vendors/base.py` + `vendors/akshare_vendor.py` | `AKShareVendor` 实现 `get_stock_list`、`get_daily_data`、`get_fundamentals` 等方法 |
| 7.2.3 | 实现 mock 供应商用于测试 | `backend/app/core/data/vendors/mock_vendor.py` | 可在测试或降级场景替换 AKShare |
| 7.2.4 | 接入 AKShare 财务数据接口 | `backend/app/core/data/vendors/akshare_vendor.py` | 可获取资产负债表、利润表、现金流量表关键字段 |
| 7.2.5 | 实现基本面指标计算 | `backend/app/core/analysis/fundamentals.py` | 计算 PE_TTM、PB、ROE、毛利率、净利率、营收增长率、净利润增长率、资产负债率 |
| 7.2.6 | 创建基本面数据模型 | `backend/app/models/stock_fundamental.py` | 新增 `StockFundamental` 表；完成 Alembic 迁移 |
| 7.2.7 | 实现验证市场快照机制 | `backend/app/core/data/verified_snapshot.py` | `get_verified_market_snapshot(stock_code)` 返回标准化价格对象；AI 分析前强制调用 |
| 7.2.8 | 数据新鲜度检查 | `backend/app/core/data/interface.py` | 拒绝超过 N 个交易日的陈旧数据；返回 `DataStaleError` |
| 7.2.9 | 迁移现有 `akshare_client.py` 到供应商层 | `backend/app/core/data/akshare_client.py` | 保留兼容包装，内部调用 `DataVendorRouter` |

**✅ 7.2 已完成**

**📅 7.2 里程碑**: 数据可切换供应商，基本面数据可用，分析前价格口径统一

### 7.3 P2 - 多智能体分析流水线（Week 5-8）

#### 7.3.1 分析师团队

| 任务 ID | 任务描述 | 目标文件 | 验收标准 |
|---|---|---|---|
| 7.3.1.1 | 实现技术面分析师 | `backend/app/core/ai/agents/technical_analyst.py` | 输入 indicators + trend + verified snapshot；输出 `TechnicalAnalysisReport` |
| 7.3.1.2 | 实现基本面分析师 | `backend/app/core/ai/agents/fundamentals_analyst.py` | 输入 `StockFundamental` + 行业均值；输出基本面报告 schema |
| 7.3.1.3 | 实现情绪分析师 | `backend/app/core/ai/agents/sentiment_analyst.py` | 输入近期新闻列表；输出情绪带、分数、置信度、叙述 |
| 7.3.1.4 | 实现新闻/事件分析师 | `backend/app/core/ai/agents/news_analyst.py` | 输入个股新闻 + 宏观/政策事件；输出事件影响评估 |

#### 7.3.2 研究团队（多空辩论）

| 任务 ID | 任务描述 | 目标文件 | 验收标准 |
|---|---|---|---|
| 7.3.2.1 | 实现牛市研究员 | `backend/app/core/ai/agents/bull_researcher.py` | 基于分析师报告提炼最强看涨逻辑 |
| 7.3.2.2 | 实现熊市研究员 | `backend/app/core/ai/agents/bear_researcher.py` | 基于分析师报告提炼最强看跌逻辑与风险 |
| 7.3.2.3 | 实现研究经理 | `backend/app/core/ai/agents/research_manager.py` | 综合多空观点，输出 5 级评级（强烈买入/买入/观望/卖出/强烈卖出）和投资计划 |

#### 7.3.3 风险管理团队

| 任务 ID | 任务描述 | 目标文件 | 验收标准 |
|---|---|---|---|
| 7.3.3.1 | 实现激进风险分析师 | `backend/app/core/ai/agents/risk_mgmt/aggressive_analyst.py` | 评估上行空间和激进买入理由 |
| 7.3.3.2 | 实现保守风险分析师 | `backend/app/core/ai/agents/risk_mgmt/conservative_analyst.py` | 评估下行风险、止损必要性、仓位控制 |
| 7.3.3.3 | 实现中性风险分析师 | `backend/app/core/ai/agents/risk_mgmt/neutral_analyst.py` | 平衡激进与保守观点，输出风险调整建议 |

#### 7.3.4 交易与投资组合管理

| 任务 ID | 任务描述 | 目标文件 | 验收标准 |
|---|---|---|---|
| 7.3.4.1 | 实现交易员 | `backend/app/core/ai/agents/trader.py` | 将研究计划转化为具体交易提案（行动、入场价、止损、仓位） |
| 7.3.4.2 | 实现投资组合经理 | `backend/app/core/ai/agents/portfolio_manager.py` | 综合所有输入输出最终 `PortfolioDecision`（评级、摘要、论点、价格目标、时间范围） |

#### 7.3.5 编排与 API

| 任务 ID | 任务描述 | 目标文件 | 验收标准 |
|---|---|---|---|
| 7.3.5.1 | 实现多智能体编排器 | `backend/app/core/ai/orchestrator.py` | 用 `asyncio.gather` 并行运行独立分析师；顺序运行辩论和决策节点 |
| 7.3.5.2 | 定义完整分析状态对象 | `backend/app/core/ai/state.py` | 包含所有子报告、消息、股票信息、当前步骤 |
| 7.3.5.3 | 更新分析 API | `backend/app/api/v1/analysis.py` | 新增 `/api/v1/analysis/{code}/full` 返回完整多智能体分析树；保留旧接口兼容 |
| 7.3.5.4 | 为每个智能体增加错误降级 | 各 `*_analyst.py` | 单个分析师失败时不中断流程，输出降级报告并记录日志 |

**✅ 7.3 已完成**

**📅 7.3 里程碑**: 多智能体流水线可运行，输出包含技术面/基本面/情绪/新闻/多空/风险/最终决策

### 7.4 P3 - 记忆、反思与体验增强（Week 9-10）

| 任务 ID | 任务描述 | 目标文件 | 验收标准 |
|---|---|---|---|
| 7.4.1 | 创建决策历史模型 | `backend/app/models/ai_analysis_history.py` | 新增 `AIAnalysisHistory` 表，记录最终评级、价位、时间范围 |
| 7.4.2 | 实现决策日志记录 | `backend/app/core/ai/memory.py` | 每次 `PortfolioDecision` 生成后写入历史 |
| 7.4.3 | 实现延迟反思机制 | `backend/app/core/ai/memory.py` | 到达建议时间范围后计算实际收益，生成反思并更新记录 |
| 7.4.4 | 在历史分析中注入经验教训 | `backend/app/core/ai/agents/portfolio_manager.py` | prompt 中携带同代码最近 5 条历史 + 其他代码最近 3 条反思 |
| 7.4.5 | 前端分析进度组件 | `frontend/src/components/AnalysisProgress.vue` | 显示当前正在运行的智能体名称和状态 |
| 7.4.6 | 后端分析状态查询接口 | `backend/app/api/v1/analysis.py` | 新增 `/api/v1/analysis/{code}/status` |
| 7.4.7 | 前端集成进度展示 | `frontend/src/views/StockAnalysis.vue` | 分析时显示进度条，完成后展示完整报告 |
| 7.4.8 | 历史分析对比组件 | `frontend/src/components/AnalysisHistory.vue` | 展示同股票历次分析评级和关键价位变化 |
| 7.4.9 | 完整报告保存 | `backend/app/services/analysis_service.py` | 将多智能体完整报告树持久化到 `AIAnalysisHistory` |
| 7.4.10 | 增加输出语言配置 | `backend/app/config.py` | 新增 `OUTPUT_LANGUAGE` 环境变量；AI prompt 动态注入语言要求 |
| 7.4.11 | 增加 AI 温度配置 | `backend/app/config.py` | 新增 `AI_TEMPERATURE` 环境变量；分析类任务默认 0.2-0.3 |

**✅ 7.4 已完成**

**📅 7.4 里程碑**: 系统可积累历史经验，前端可感知分析进度，输出行为可配置

### 7.5 测试与验收（贯穿 Phase 7）

| 任务 ID | 任务描述 | 目标文件/目录 | 验收标准 |
|---|---|---|---|
| 7.5.1 | 为 schema 输出编写单元测试 | `backend/tests/test_ai_schemas.py` | 覆盖正常输出、字段缺失、解析失败回退 |
| 7.5.2 | 为供应商抽象层编写测试 | `backend/tests/test_data_vendors.py` | 覆盖主供应商失败回退、mock 供应商 |
| 7.5.3 | 为验证市场快照编写测试 | `backend/tests/test_verified_snapshot.py` | 覆盖新鲜数据接受、陈旧数据拒绝 |
| 7.5.4 | 为多智能体编排编写集成测试 | `backend/tests/test_ai_orchestrator.py` | 覆盖完整流程和单个分析师失败降级 |
| 7.5.5 | 为邮件渲染编写回归测试 | `backend/tests/test_email_rendering.py` | 确保 `daily_report.html` 字段与数据结构一致 |
| 7.5.6 | 为基本面计算编写测试 | `backend/tests/test_fundamentals.py` | 覆盖 PE/PB/ROE 等指标计算 |
| 7.5.7 | 更新 API 文档 | `docs/api.md` 或 README | 新增 `/analysis/{code}/full`、`/analysis/{code}/status` 文档 |
| 7.5.8 | 更新环境变量示例 | `.env.example` | 新增 `OUTPUT_LANGUAGE`、`AI_TEMPERATURE` |

**✅ 7.5 已完成**

---

## Phase 7 关键里程碑时间线

| 里程碑 | 时间 | 交付物 |
|---|---|---|
| P0 完成 | Week 2 末 | AI 输出稳定、邮件晨报修复、缓存生效 |
| P1 完成 | Week 4 末 | 供应商抽象、基本面数据、验证快照可用 |
| P2 完成 | Week 8 末 | 多智能体流水线可运行并输出最终决策 |
| P3 完成 | Week 10 末 | 记忆反思、进度展示、历史对比上线 |

**Phase 7 总计约 10 周**

---

## 🎯 Phase 7 优先级标注

### 🔴 P0 - 必须先完成
- 7.1.1 ~ 7.1.7：结构化输出、邮件修复、缓存、数据不可用信号、免责声明

### 🟠 P1 - 重要基础
- 7.2.1 ~ 7.2.9：供应商抽象、基本面数据、验证快照

### 🟡 P2 - 核心升级
- 7.3.1.1 ~ 7.3.5.4：多智能体流水线

### 🟢 P3 - 体验增强
- 7.4.1 ~ 7.4.11：记忆反思、进度展示、配置化

---

*最后更新: 2026-07-28*
*版本: v1.2*
*状态: Phase 7 全部任务已完成*
*新增章节: Phase 7 - TradingAgents 机制借鉴与产品升级*
