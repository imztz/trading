# 股票数据分析与邮件推送平台 - 项目计划书

## 一、项目概述

### 1.1 项目愿景
构建一个股票数据分析平台，为用户提供专业的技术分析、智能解读和每日邮件晨报服务，帮助用户及时掌握关注股票的动态。

### 1.2 核心功能
- 📊 **股票数据分析**：多维度技术指标计算与趋势分析
- 🤖 **智能分析说明**：基于技术指标生成专业的分析解读
- 📧 **邮件推送服务**：每日自动推送关注股票的行情分析和相关新闻

---

## 二、功能模块设计

### 2.1 股票数据分析模块

#### 2.1.1 数据覆盖范围
- **A股市场**：沪深A股全量数据
- **港股市场**：港股通标的
- **美股市场**：中概股、热门美股

#### 2.1.2 数据维度
- 实时行情数据（价格、成交量、涨跌幅）
- 历史K线数据（日K、周K、月K）
- 财务数据（基础财务指标）
- 技术指标（MACD、KDJ、RSI、BOLL、均线系统等）

#### 2.1.3 分析功能

##### 1. 技术指标计算（基础）
- 移动平均线（MA5, MA10, MA20, MA60）
- MACD 指标（DIF, DEA, 柱状图）
- KDJ 指标（K值, D值, J值）
- RSI 指标（相对强弱指标）
- 布林带（BOLL）

##### 2. 资金流向分析（新增）
- **个股资金流向**：主力资金、散户资金、大单/中单/小单净流入
- **板块资金流向**：行业板块、概念板块资金流入流出统计
- **资金趋势**：近1日/3日/5日/10日/20日资金累计流向
- **资金强度**：资金流入强度 = 净流入额 / 成交额

##### 3. 板块热点分析（新增）
- **板块涨幅排行**：日/周/月维度板块涨跌幅排名
- **板块资金热度**：资金流入占比、换手率、量比
- **热点持续性**：连续上涨天数、资金持续流入天数
- **板块轮动监测**：板块间资金流动趋势

##### 4. 事件催化分析（新增）
- **政策事件跟踪**：产业政策、监管政策、宏观政策调整
- **国际事件监测**：地缘政治（如美伊冲突）、全球经济事件、大宗商品波动
- **行业导火索**：技术突破、产品涨价、供需变化
- **事件-板块关联图谱**：事件对相关板块的影响映射

##### 5. 板块共振分析（新增）
- **上下游联动**：产业链上下游板块联动效应
- **相关性矩阵**：板块间价格相关性、资金相关性
- **共振强度**：多板块同时启动的信号检测
- **领涨领跌识别**：龙头板块及其扩散效应

##### 6. 量价配合分析（新增）
- **量价关系识别**：
  - 量价齐升（健康上涨）
  - 量价背离（上涨放量/缩量、下跌放量/缩量）
  - 地量地价、天量天价识别
- **筹码分布**：换手率、筹码集中度、主力成本区
- **压力支撑量能**：关键价位的成交量验证
- **量价形态**：涨停放量/缩量、跌停放量等

##### 7. 策略回测系统（新增）
- **策略模板**：
  - 均线策略（金叉买入、死叉卖出）
  - 突破策略（突破前高、突破均线）
  - 资金流向策略（主力持续流入买入）
  - 事件驱动策略（政策利好买入）
  - 多因子组合策略
- **回测参数**：初始资金、仓位管理、止损止盈、滑点、手续费
- **绩效指标**：总收益率、年化收益率、最大回撤、夏普比率、胜率、盈亏比
- **回测报告**：收益曲线、回撤曲线、交易记录、月度收益分布

##### 8. 趋势分析（增强）
- 短期/中期/长期趋势判断
- 支撑位与压力位识别（结合成交量验证）
- 多空力量评估（结合资金流向）
- 趋势强度评分（综合技术面+资金面）

##### 9. 智能分析说明（增强）
- 基于技术指标生成自然语言解读
- 结合资金流向的分析说明
- 结合板块热点的定位分析
- 结合事件催化的驱动因素分析
- 给出操作建议（观望/关注/买入/卖出）
- 风险提示说明

### 2.2 邮件推送模块

#### 2.2.1 功能概述
用户可选择关注的股票（最多10只），系统每天早上开盘后自动推送邮件，包含：
- 📰 **公司新闻**：该股票相关的新闻、公告（最多5条）
- 📈 **昨日回顾**：昨日股价波动情况、成交量、涨跌幅
- 📊 **技术分析**：技术指标分析、趋势判断
- 🌅 **今日开盘**：今日开盘价、与昨日对比

#### 2.2.2 推送内容结构
```
【股票晨报 - 2026年XX月XX日】

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 关注股票：贵州茅台 (600519)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📈 昨日行情回顾
   收盘价：¥1,680.00 (+2.35%)
   成交量：125.6万手
   成交额：21.1亿元
   最高/最低：¥1,695.00 / ¥1,642.00

📊 技术分析
   MACD：金叉形成，多头趋势增强
   KDJ：K值65，尚未超买
   RSI：58，中性偏强
   均线系统：5日线上穿10日线，短期向好

   💡 操作建议：可继续持有，关注1700元压力位

📰 相关新闻
   1. [财经网] 茅台发布半年报，营收同比增长15%
   2. [证券时报] 白酒板块整体走强，机构看好...

🌅 今日开盘
   开盘价：¥1,685.00 (+0.30%)
   目前价格：¥1,688.00 (+0.48%)

⚠️ 风险提示
   大盘整体处于高位，注意控制仓位

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
此为AI自动生成分析，仅供参考，不构成投资建议
```

#### 2.2.3 推送配置
- **推送时间**：默认9:30（A股开盘后）
- **股票数量限制**：每个用户最多10只
- **邮件格式**：HTML + 纯文本双版本

---

## 三、技术架构设计

### 3.1 整体架构
```
┌─────────────────────────────────────────────────────────────┐
│                        前端展示层                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                     │
│  │ 股票列表  │ │ 技术分析 │ │  个人中心 │                     │
│  └──────────┘ └──────────┘ └──────────┘                     │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                        API网关层                              │
│                    (FastAPI + Uvicorn)                       │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                        业务逻辑层                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐        │
│  │ 股票服务  │ │ 分析服务 │ │ 邮件服务 │ │ 用户服务 │        │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘        │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                        数据处理层                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐        │
│  │ 数据获取  │ │ 指标计算 │ │ AI分析   │ │ 新闻爬虫 │        │
│  │ (AKShare)│ │ (TA-Lib) │ │(LLM API) │ │          │        │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘        │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                        数据存储层                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                     │
│  │ PostgreSQL│ │  Redis   │ │ ClickHouse│                     │
│  │ (业务数据)│ │ (缓存)   │ │ (时序数据)│                     │
│  └──────────┘ └──────────┘ └──────────┘                     │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 技术栈选型

| 层级 | 技术选型 | 说明 |
|------|----------|------|
| 后端框架 | FastAPI | 高性能异步Python框架 |
| 数据库 | PostgreSQL | 主数据库，存储业务数据 |
| 时序数据库 | ClickHouse/TimescaleDB | 股票历史数据存储 |
| 缓存 | Redis | 热点数据缓存、任务队列 |
| 任务队列 | Celery + Redis | 异步任务、定时任务 |
| 数据分析 | Pandas, NumPy, TA-Lib | 技术指标计算 |
| 回测引擎 | Backtrader / Zipline | 策略回测框架 |
| AI能力 | Claude API / OpenAI API | 智能分析说明生成 |
| 前端 | Vue3 + Element Plus | 用户界面 |
| 可视化 | ECharts | 股票K线图、指标图表 |
| 邮件服务 | SMTP / SendGrid | 邮件推送 |
| 实时数据 | WebSocket | 实时资金流向推送 |

---

## 四、数据源方案

### 4.1 股票数据

| 来源 | 覆盖范围 | 用途 |
|------|----------|------|
| **AKShare** | A股/港股/美股 | 主力数据源，免费 |
| **Tushare** | A股全量数据 | 备用数据源 |

### 4.2 新闻数据

| 来源 | 内容类型 | 获取方式 |
|------|----------|----------|
| 东方财富 | 公司新闻、公告 | API/爬虫 |
| 新浪财经 | 财经新闻 | RSS/API |

---

## 五、核心功能实现方案

### 5.1 技术指标计算

```python
# 核心指标列表
INDICATORS = {
    'MA': [5, 10, 20, 60],      # 移动平均线
    'MACD': {'fast': 12, 'slow': 26, 'signal': 9},
    'KDJ': {'n': 9, 'm1': 3, 'm2': 3},
    'RSI': [6, 12, 24],
    'BOLL': {'n': 20, 'std': 2}
}
```

### 5.2 资金流向分析实现

```python
# 资金流向分析器
class CapitalFlowAnalyzer:
    """资金流向分析器"""

    def analyze_stock_flow(self, stock_code: str, days: int = 20) -> dict:
        """
        分析个股资金流向
        Returns:
            {
                'main_force': {'inflow': float, 'outflow': float, 'net': float},
                'retail': {'inflow': float, 'outflow': float, 'net': float},
                'large_orders': {'net': float, 'count': int},      # 大单
                'medium_orders': {'net': float, 'count': int},     # 中单
                'small_orders': {'net': float, 'count': int},      # 小单
                'trend': {
                    '1d': float, '3d': float, '5d': float,
                    '10d': float, '20d': float
                },
                'intensity': float,  # 资金强度 = 净流入 / 成交额
                'signal': 'INFLOW'/'OUTFLOW'/'NEUTRAL'
            }
        """
        pass

    def analyze_sector_flow(self, sector_code: str, period: str = '1m') -> dict:
        """
        分析板块资金流向
        Args:
            period: '1d', '1w', '1m' (日/周/月)
        """
        pass

    def get_sector_ranking(self, sort_by: str = 'net_inflow', top_n: int = 20) -> list:
        """
        获取板块资金流向排名
        """
        pass
```

### 5.3 板块热点分析实现

```python
class SectorHeatAnalyzer:
    """板块热点分析器"""

    def calculate_heat_score(self, sector_code: str) -> dict:
        """
        计算板块热度评分
        Returns:
            {
                'heat_score': 0-100,           # 综合热度分
                'price_momentum': float,        # 价格动量
                'volume_ratio': float,          # 量比
                'turnover_rate': float,         # 板块换手率
                'fund_inflow_rank': int,        # 资金流入排名
                'consecutive_up_days': int,     # 连涨天数
                'fund_consecutive_inflow': int, # 资金持续流入天数
                'leading_stocks': [...],        # 领涨个股
                'is_hot': bool                  # 是否热点板块
            }
        """
        pass

    def detect_sector_rotation(self) -> dict:
        """
        检测板块轮动
        Returns:
            {
                'rising_sectors': [...],    # 资金流入增加的板块
                'falling_sectors': [...],   # 资金流出的板块
                'rotation_pattern': str,    # 轮动模式
                'emerging_hot': [...]       # 新兴热点
            }
        """
        pass

    def get_hot_sectors(self, days: int = 5, top_n: int = 10) -> list:
        """
        获取近期热点板块
        """
        pass
```

### 5.4 事件催化分析实现

```python
class EventCatalystAnalyzer:
    """事件催化分析器"""

    # 事件类型定义
    EVENT_TYPES = {
        'POLICY': '政策调整',
        'GEOPOLITICAL': '地缘政治',
        'ECONOMIC': '经济事件',
        'INDUSTRY': '行业事件',
        'COMPANY': '公司事件'
    }

    def track_policy_events(self) -> list:
        """
        跟踪政策事件
        Returns:
            [{
                'event_id': str,
                'type': 'POLICY',
                'title': str,
                'content': str,
                'publish_time': datetime,
                'affected_sectors': [...],
                'impact_level': 'HIGH'/'MEDIUM'/'LOW',
                'sentiment': 'POSITIVE'/'NEGATIVE'/'NEUTRAL'
            }]
        """
        pass

    def track_geopolitical_events(self) -> list:
        """
        跟踪地缘政治事件（如美伊冲突等）
        """
        pass

    def analyze_event_impact(self, event_id: str) -> dict:
        """
        分析事件对板块的影响
        Returns:
            {
                'direct_impact_sectors': [...],   # 直接影响板块
                'indirect_impact_sectors': [...], # 间接影响板块
                'historical_similar': [...],      # 历史类似事件
                'expected_duration': str,         # 预期持续时间
                'catalyst_strength': 0-100        # 催化剂强度
            }
        """
        pass

    def match_sector_with_events(self, sector_code: str) -> list:
        """
        匹配板块相关事件
        """
        pass
```

### 5.5 板块共振分析实现

```python
class SectorResonanceAnalyzer:
    """板块共振分析器"""

    def build_correlation_matrix(self, sectors: list, period: str = '20d') -> pd.DataFrame:
        """
        构建板块相关性矩阵
        Returns:
            DataFrame: 板块间价格相关系数矩阵
        """
        pass

    def detect_resonance(self, focus_sector: str) -> dict:
        """
        检测板块共振
        Returns:
            {
                'resonance_sectors': [...],      # 共振板块列表
                'resonance_strength': float,      # 共振强度 0-100
                'resonance_type': 'UP'/'DOWN',    # 共振方向
                'correlation_coefficients': {...},# 相关系数
                'fund_flow_correlation': float,   # 资金流向相关性
                'is_leader': bool,                # 是否为龙头
                'leader_sector': str              # 龙头板块（如果不是自己）
            }
        """
        pass

    def analyze_industry_chain(self, industry: str) -> dict:
        """
        分析产业链联动
        Returns:
            {
                'upstream': [...],     # 上游板块
                'downstream': [...],   # 下游板块
                'linkage_strength': {...},
                'synchronization': float  # 同步率
            }
        """
        pass

    def detect_sector_clusters(self) -> list:
        """
        检测板块集群（同时启动的板块组）
        """
        pass
```

### 5.6 量价配合分析实现

```python
class VolumePriceAnalyzer:
    """量价配合分析器"""

    def analyze_volume_price_relationship(self, stock_code: str) -> dict:
        """
        分析量价关系
        Returns:
            {
                'pattern': str,              # 量价形态
                'volume_trend': 'UP'/'DOWN'/'FLAT',
                'price_trend': 'UP'/'DOWN'/'FLAT',
                'relationship': str,          # 量价关系描述
                'health_score': 0-100,        # 健康度评分
                'signals': [...]              # 信号列表
            }
        """
        pass

    def detect_divergence(self, stock_code: str) -> dict:
        """
        检测量价背离
        Returns:
            {
                'has_divergence': bool,
                'divergence_type': 'TOP'/'BOTTOM'/'NONE',
                'strength': 0-100,
                'description': str
            }
        """
        pass

    def analyze_chip_distribution(self, stock_code: str) -> dict:
        """
        分析筹码分布
        Returns:
            {
                'concentration': float,       # 筹码集中度
                'main_cost_zone': (low, high),# 主力成本区
                'profit_ratio': float,        # 获利盘比例
                'locked_chips': float         # 锁定筹码比例
            }
        """
        pass

    def validate_support_resistance(self, stock_code: str, level_type: str, price: float) -> dict:
        """
        验证支撑/压力位（通过成交量）
        """
        pass

    # 量价形态识别
    PATTERNS = {
        'VOLUME_PRICE_RISE': '量价齐升',
        'VOLUME_RISE_PRICE_FLAT': '量增价平',
        'VOLUME_FALL_PRICE_RISE': '量缩价涨',
        'VOLUME_PRICE_FALL': '量价齐跌',
        'LIMIT_UP_SHRINK': '涨停缩量',
        'LIMIT_UP_EXPAND': '涨停放量',
        'EXTREME_SHRINK': '极端缩量'
    }
```

### 5.7 策略回测系统实现

```python
class BacktestEngine:
    """策略回测引擎"""

    def __init__(self, initial_capital: float = 100000):
        self.initial_capital = initial_capital
        self.commission = 0.0003      # 手续费 0.03%
        self.slippage = 0.001         # 滑点 0.1%
        self.tax = 0.001              # 印花税 0.1%（卖出）

    def run_backtest(self, strategy: BaseStrategy,
                     stock_codes: list,
                     start_date: str,
                     end_date: str) -> dict:
        """
        执行回测
        Returns:
            {
                'total_return': float,           # 总收益率
                'annualized_return': float,      # 年化收益率
                'max_drawdown': float,           # 最大回撤
                'sharpe_ratio': float,           # 夏普比率
                'win_rate': float,               # 胜率
                'profit_loss_ratio': float,      # 盈亏比
                'trade_count': int,              # 交易次数
                'equity_curve': [...],           # 权益曲线
                'drawdown_curve': [...],         # 回撤曲线
                'trades': [...],                 # 交易记录
                'monthly_returns': {...}         # 月度收益
            }
        """
        pass

# 策略基类
class BaseStrategy:
    """策略基类"""

    def initialize(self, context):
        """初始化策略"""
        pass

    def handle_data(self, context, data):
        """处理每一根K线"""
        pass

    def should_buy(self, data) -> bool:
        """买入信号"""
        pass

    def should_sell(self, data) -> bool:
        """卖出信号"""
        pass

# 预置策略
class MACrossStrategy(BaseStrategy):
    """均线金叉死叉策略"""
    def __init__(self, short_window=5, long_window=20):
        self.short_window = short_window
        self.long_window = long_window

class BreakoutStrategy(BaseStrategy):
    """突破策略"""
    def __init__(self, lookback=20):
        self.lookback = lookback

class CapitalFlowStrategy(BaseStrategy):
    """资金流向策略"""
    def __init__(self, inflow_days=3, threshold=1000000):
        self.inflow_days = inflow_days
        self.threshold = threshold

class EventDrivenStrategy(BaseStrategy):
    """事件驱动策略"""
    def __init__(self, event_types=None):
        self.event_types = event_types or ['POLICY']

class MultiFactorStrategy(BaseStrategy):
    """多因子组合策略"""
    def __init__(self, factors=None):
        self.factors = factors or ['momentum', 'fund_flow', 'technical']
```

### 5.8 综合趋势分析算法（增强）

```python
def analyze_trend_enhanced(df, capital_flow=None, sector_data=None):
    """
    综合判断股票趋势（增强版，结合技术面+资金面+板块面）
    Returns:
        {
            'short_term': 'UP'/'DOWN'/'CONSOLIDATION',
            'medium_term': 'UP'/'DOWN'/'CONSOLIDATION',
            'strength': 0-100,
            'technical_score': 0-100,
            'fund_score': 0-100,
            'sector_score': 0-100,
            'signals': [...],
            'capital_flow_trend': 'INFLOW'/'OUTFLOW',
            'sector_rank': int,
            'resonance_info': {...}
        }
    """
    # 1. 均线系统分析
    # 2. MACD趋势确认
    # 3. 成交量配合度
    # 4. 支撑压力位计算
    # 5. 资金流向分析（新增）
    # 6. 板块热度分析（新增）
    # 7. 量价配合验证（新增）
```

### 5.9 AI 分析说明生成（增强版）

```python
# 综合多维度分析提示词
COMPREHENSIVE_ANALYSIS_PROMPT = """
你是一位专业的股票分析师，请根据以下多维度数据生成综合分析报告：

【股票信息】
股票代码：{code}
股票名称：{name}
所属板块：{sector}
当前价格：{price}

【技术面分析】
MACD：{macd_status}
KDJ：{kdj_status}
RSI：{rsi_value}
均线排列：{ma_status}
量价关系：{volume_price_pattern}

【资金流向】
主力资金：{main_flow}（{main_flow_trend}）
近5日净流入：{flow_5d}
资金强度：{flow_intensity}
大单动向：{large_order_signal}

【板块热度】
板块排名：第{sector_rank}名
板块热度分：{sector_heat_score}/100
板块资金流向：{sector_flow}
连涨天数：{consecutive_up_days}天

【事件催化】
近期相关事件：
{events}
事件影响：{event_impact}

【板块共振】
共振板块：{resonance_sectors}
共振强度：{resonance_strength}/100
是否为龙头：{is_leader}

【量价配合】
量价形态：{volume_price_pattern}
筹码集中度：{chip_concentration}
主力成本区：{main_cost_zone}

请生成：
1. 技术面综述（结合量价配合）
2. 资金面分析（主力资金动向解读）
3. 板块定位（在板块中的位置）
4. 事件驱动因素（如有）
5. 共振效应分析（与相关板块联动）
6. 综合操作建议（强烈买入/买入/持有/观望/卖出）
7. 目标价位与止损位
8. 风险提示
"""

# 板块分析提示词
SECTOR_ANALYSIS_PROMPT = """
分析板块【{sector_name}】的投资机会：

【板块数据】
今日涨跌幅：{change_pct}%
板块换手率：{turnover_rate}%
板块量比：{volume_ratio}
资金净流入：{net_inflow}亿元

【板块内个股】
领涨股：{leading_stocks}
领跌股：{lagging_stocks}
涨停家数：{limit_up_count}
跌停家数：{limit_down_count}

【关联事件】
{related_events}

【产业链】
上游板块：{upstream_sectors}
下游板块：{downstream_sectors}
联动强度：{linkage_strength}

请分析：
1. 板块上涨逻辑与驱动因素
2. 板块持续性判断
3. 重点关注个股
4. 产业链传导效应
"""

# 事件催化分析提示词
EVENT_CATALYST_PROMPT = """
分析事件对股票/板块的影响：

【事件信息】
事件类型：{event_type}
事件标题：{event_title}
事件内容：{event_content}
发生时间：{event_time}

【历史类似事件】
{historical_similar_events}

【受影响板块】
{direct_impact_sectors}

请分析：
1. 事件性质与影响级别（重大/重要/一般）
2. 直接受益板块/个股
3. 间接受益板块/个股
4. 预期持续时间
5. 历史类似事件的市场反应
6. 投资策略建议
"""
```

### 5.4 邮件推送服务

```python
class DailyReportGenerator:
    """每日晨报生成器"""

    async def generate_report(self, user_id: int, stock_code: str) -> dict:
        # 1. 获取股票基础信息
        # 2. 获取昨日行情数据
        # 3. 获取今日开盘数据
        # 4. 获取相关新闻
        # 5. 技术分析
        # 6. 生成AI分析摘要
        pass

# Celery 定时任务
beat_schedule = {
    'send-morning-reports': {
        'task': 'send_daily_reports',
        'schedule': crontab(hour=9, minute=30),
    },
}
```

---

## 六、项目目录结构

```
stock-platform/
├── README.md
├── plan.md
├── CLAUDE.md
├── requirements.txt
├── docker-compose.yml
├── .env.example
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── stocks.py       # 股票相关接口
│   │   │       ├── analysis.py     # 分析接口
│   │   │       ├── subscriptions.py # 订阅管理接口
│   │   │       └── users.py        # 用户接口
│   │   │
│   │   ├── services/
│   │   │   ├── stock_service.py
│   │   │   ├── analysis_service.py
│   │   │   ├── email_service.py
│   │   │   └── subscription_service.py
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── stock.py
│   │   │   ├── subscription.py
│   │   │   ├── capital_flow.py       # 资金流向数据（新增）
│   │   │   ├── sector.py             # 板块数据（新增）
│   │   │   ├── sector_flow.py        # 板块资金流向（新增）
│   │   │   ├── event.py              # 事件数据（新增）
│   │   │   ├── strategy.py           # 策略配置（新增）
│   │   │   └── backtest_result.py    # 回测结果（新增）
│   │   │
│   │   ├── core/
│   │   │   ├── analysis/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── indicators.py           # 技术指标计算
│   │   │   │   ├── trend_analyzer.py       # 趋势分析
│   │   │   │   ├── capital_flow.py         # 资金流向分析（新增）
│   │   │   │   ├── sector_heat.py          # 板块热点分析（新增）
│   │   │   │   ├── event_catalyst.py       # 事件催化分析（新增）
│   │   │   │   ├── sector_resonance.py     # 板块共振分析（新增）
│   │   │   │   ├── volume_price.py         # 量价配合分析（新增）
│   │   │   │   └── backtest/               # 策略回测（新增）
│   │   │   │       ├── __init__.py
│   │   │   │       ├── engine.py           # 回测引擎
│   │   │   │       ├── strategies/         # 策略库
│   │   │   │       │   ├── base.py
│   │   │   │       │   ├── ma_cross.py
│   │   │   │       │   ├── breakout.py
│   │   │   │       │   ├── capital_flow.py
│   │   │   │       │   ├── event_driven.py
│   │   │   │       │   └── multi_factor.py
│   │   │   │       └── metrics.py          # 绩效指标计算
│   │   │   │
│   │   │   ├── data/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── akshare_client.py
│   │   │   │   └── sector_data.py          # 板块数据获取（新增）
│   │   │   │
│   │   │   ├── ai/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── analysis_generator.py
│   │   │   │   └── prompts.py              # 提示词模板
│   │   │   │
│   │   │   └── notifications/
│   │   │       ├── __init__.py
│   │   │       ├── email_sender.py
│   │   │       ├── report_generator.py
│   │   │       └── templates/
│   │   │           ├── daily_report.html
│   │   │           ├── daily_report.txt
│   │   │           ├── sector_report.html  # 板块分析报告（新增）
│   │   │           └── backtest_report.html # 回测报告（新增）
│   │   │
│   │   └── db/
│   │       ├── __init__.py
│   │       ├── connection.py
│   │       └── migrations/
│   │
│   ├── celery_app.py
│   └── tests/
│
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.js
│       ├── App.vue
│       ├── router/
│       ├── views/
│       │   ├── Home.vue
│       │   ├── StockList.vue
│       │   ├── StockAnalysis.vue
│       │   ├── SectorAnalysis.vue       # 板块分析（新增）
│       │   ├── CapitalFlow.vue          # 资金流向（新增）
│       │   ├── EventMonitor.vue         # 事件监控（新增）
│       │   ├── Backtest.vue             # 策略回测（新增）
│       │   ├── Subscriptions.vue
│       │   └── Profile.vue
│       ├── components/
│       │   ├── KLineChart.vue
│       │   ├── IndicatorPanel.vue
│       │   ├── AnalysisCard.vue
│       │   ├── CapitalFlowChart.vue     # 资金流向图（新增）
│       │   ├── SectorHeatmap.vue        # 板块热力图（新增）
│       │   ├── SectorRanking.vue        # 板块排行（新增）
│       │   ├── EventTimeline.vue        # 事件时间线（新增）
│       │   ├── VolumePriceAnalysis.vue  # 量价分析（新增）
│       │   ├── ResonanceNetwork.vue     # 共振网络图（新增）
│       │   ├── BacktestChart.vue        # 回测图表（新增）
│       │   └── TradeLog.vue             # 交易记录（新增）
│       └── api/
│
├── crawler/
│   └── news_spider.py
│
├── notebooks/
│   └── indicator_research.ipynb
│
└── scripts/
    ├── init_db.py
    └── test_email.py
```

---

## 七、详细任务清单

### Phase 1: 基础框架搭建（第1-2周）

#### 1.1 项目初始化
- [ ] **1.1.1** 创建项目目录结构
- [ ] **1.1.2** 初始化 Git 仓库，配置 .gitignore
- [ ] **1.1.3** 创建 Python 虚拟环境，生成 requirements.txt
- [ ] **1.1.4** 配置 Docker 和 docker-compose.yml
- [ ] **1.1.5** 创建 .env.example 环境变量模板

#### 1.2 后端基础框架
- [ ] **1.2.1** 初始化 FastAPI 项目
- [ ] **1.2.2** 创建 main.py 入口，配置 CORS
- [ ] **1.2.3** 设计配置管理系统（pydantic-settings）
- [ ] **1.2.4** 配置日志系统和异常处理
- [ ] **1.2.5** 创建 API 路由结构

#### 1.3 数据库设计
- [ ] **1.3.1** 设计数据库表结构（用户、股票、订阅）
- [ ] **1.3.2** 配置 PostgreSQL 连接（SQLAlchemy async）
- [ ] **1.3.3** 配置 Redis 连接
- [ ] **1.3.4** 创建数据模型（User, Stock, Subscription）
- [ ] **1.3.5** 配置 Alembic 迁移工具
- [ ] **1.3.6** 创建初始迁移脚本

#### 1.4 定时任务配置（APScheduler）
- [ ] **1.4.1** 安装 APScheduler 库
- [ ] **1.4.2** 配置异步任务调度器
- [ ] **1.4.3** 配置定时任务（每日9:30推送）

#### 1.5 前端基础框架
- [ ] **1.5.1** 初始化 Vue3 + Vite 项目
- [ ] **1.5.2** 配置 Element Plus UI 库
- [ ] **1.5.3** 配置 Vue Router 和 Pinia
- [ ] **1.5.4** 配置 Axios HTTP 客户端
- [ ] **1.5.5** 创建基础布局组件

#### 1.6 数据获取层
- [ ] **1.6.1** 安装并测试 AKShare
- [ ] **1.6.2** 封装 AKShare 客户端类
- [ ] **1.6.3** 实现股票基础信息获取
- [ ] **1.6.4** 实现历史K线数据获取
- [ ] **1.6.5** 实现实时行情数据获取
- [ ] **1.6.6** 添加异常处理和缓存

---

### Phase 2: 股票数据分析系统（第3-5周）

#### 2.1 股票数据服务
- [ ] **2.1.1** 创建 StockService 服务类
- [ ] **2.1.2** 实现股票列表查询接口（分页、搜索）
- [ ] **2.1.3** 实现股票详情查询接口
- [ ] **2.1.4** 实现股票数据同步任务

#### 2.2 技术指标计算
- [ ] **2.2.1** 安装 TA-Lib 库
- [ ] **2.2.2** 封装 TA-Lib 指标计算类
- [ ] **2.2.3** 实现 MA 指标（5, 10, 20, 60）
- [ ] **2.2.4** 实现 MACD 指标
- [ ] **2.2.5** 实现 KDJ 指标
- [ ] **2.2.6** 实现 RSI 指标
- [ ] **2.2.7** 实现 BOLL 指标
- [ ] **2.2.8** 创建指标计算缓存

#### 2.3 资金流向分析模块（新增）
- [ ] **2.3.1** 封装AKShare资金流数据接口
- [ ] **2.3.2** 实现个股资金流向获取（主力/散户/大单/中单/小单）
- [ ] **2.3.3** 实现板块资金流向获取（行业板块、概念板块）
- [ ] **2.3.4** 实现资金流向趋势计算（1日/3日/5日/10日/20日）
- [ ] **2.3.5** 实现资金强度计算与排名
- [ ] **2.3.6** 创建资金流向数据缓存机制
- [ ] **2.3.7** 开发资金流向可视化组件

#### 2.4 板块热点分析模块（新增）
- [ ] **2.4.1** 获取板块成分股数据
- [ ] **2.4.2** 计算板块涨幅、换手率、量比
- [ ] **2.4.3** 实现板块热度评分算法
- [ ] **2.4.4** 识别连涨板块与资金持续流入板块
- [ ] **2.4.5** 实现板块轮动检测算法
- [ ] **2.4.6** 开发板块热力图展示
- [ ] **2.4.7** 实现领涨领跌板块排行榜

#### 2.5 事件催化分析模块（新增）
- [ ] **2.5.1** 设计事件数据结构（政策/地缘政治/行业/公司）
- [ ] **2.5.2** 实现政策事件爬虫与解析
- [ ] **2.5.3** 实现国际新闻事件跟踪（地缘冲突等）
- [ ] **2.5.4** 构建事件-板块关联图谱
- [ ] **2.5.5** 实现事件影响强度评估
- [ ] **2.5.6** 开发事件时间线与提醒功能
- [ ] **2.5.7** 实现历史类似事件匹配

#### 2.6 板块共振分析模块（新增）
- [ ] **2.6.1** 计算板块间价格相关系数矩阵
- [ ] **2.6.2** 计算板块间资金流向相关性
- [ ] **2.6.3** 实现板块共振检测算法
- [ ] **2.6.4** 识别龙头板块与跟风板块
- [ ] **2.6.5** 分析产业链上下游联动关系
- [ ] **2.6.6** 开发板块共振可视化（网络图）
- [ ] **2.6.7** 实现板块集群检测

#### 2.7 量价配合分析模块（新增）
- [ ] **2.7.1** 实现量价关系识别（量价齐升、背离等）
- [ ] **2.7.2** 实现顶部/底部背离检测
- [ ] **2.7.3** 计算筹码分布与集中度
- [ ] **2.7.4** 识别主力成本区与获利盘
- [ ] **2.7.5** 验证支撑/压力位成交量
- [ ] **2.7.6** 识别涨停/跌停量能特征
- [ ] **2.7.7** 开发量价分析图表组件

#### 2.8 策略回测系统（新增）
- [ ] **2.8.1** 调研并集成回测框架（Backtrader/Zipline）
- [ ] **2.8.2** 设计策略基类与接口
- [ ] **2.8.3** 实现均线策略（金叉买入/死叉卖出）
- [ ] **2.8.4** 实现突破策略（突破前高/均线）
- [ ] **2.8.5** 实现资金流向策略（主力持续流入买入）
- [ ] **2.8.6** 实现事件驱动策略（政策利好买入）
- [ ] **2.8.7** 实现多因子组合策略
- [ ] **2.8.8** 计算回测绩效指标（收益率、回撤、夏普比率、胜率等）
- [ ] **2.8.9** 生成回测报告（收益曲线、交易记录）
- [ ] **2.8.10** 开发策略回测可视化界面

#### 2.9 趋势分析（增强）
- [ ] **2.9.1** 实现短期趋势分析（5-10日）
- [ ] **2.9.2** 实现中期趋势分析（20-60日）
- [ ] **2.9.3** 实现支撑位/压力位计算（结合成交量）
- [ ] **2.9.4** 创建综合趋势评分（技术面+资金面+板块面）
- [ ] **2.9.5** 创建趋势分析服务

#### 2.10 AI 分析模块（增强）
- [ ] **2.10.1** 配置公司内部模型接口
- [ ] **2.10.2** 设计技术指标分析提示词模板
- [ ] **2.10.3** 设计资金流向分析提示词模板（新增）
- [ ] **2.10.4** 设计板块热点分析提示词模板（新增）
- [ ] **2.10.5** 设计事件催化分析提示词模板（新增）
- [ ] **2.10.6** 设计量价配合分析提示词模板（新增）
- [ ] **2.10.7** 实现多维度综合分析生成
- [ ] **2.10.8** 实现操作建议生成
- [ ] **2.10.9** 实现风险提示生成
- [ ] **2.10.10** 添加接口调用限流和缓存

#### 2.11 分析 API 接口（增强）
- [ ] **2.11.1** 创建 Analysis API 路由
- [ ] **2.11.2** 实现技术指标查询接口
- [ ] **2.11.3** 实现资金流向查询接口（新增）
- [ ] **2.11.4** 实现板块热点查询接口（新增）
- [ ] **2.11.5** 实现事件催化查询接口（新增）
- [ ] **2.11.6** 实现板块共振查询接口（新增）
- [ ] **2.11.7** 实现量价配合查询接口（新增）
- [ ] **2.11.8** 实现策略回测接口（新增）
- [ ] **2.11.9** 实现趋势分析查询接口
- [ ] **2.11.10** 实现智能分析说明接口
- [ ] **2.11.11** 实现综合分析报告接口

#### 2.6 前端数据可视化
- [ ] **2.6.1** 集成 ECharts 图表库
- [ ] **2.6.2** 实现股票K线图组件
- [ ] **2.6.3** 实现技术指标叠加显示
- [ ] **2.6.4** 实现指标独立图表
- [ ] **2.6.5** 创建股票分析页面
- [ ] **2.6.6** 实现分析报告展示

---

### Phase 3: 邮件推送系统（第6-8周）

#### 3.1 订阅管理功能
- [ ] **3.1.1** 设计订阅数据模型（StockSubscription）
- [ ] **3.1.2** 实现股票订阅接口（添加/删除）
- [ ] **3.1.3** 实现订阅列表查询接口
- [ ] **3.1.4** 创建订阅管理前端页面

#### 3.2 邮件服务集成
- [ ] **3.2.1** 配置 SMTP 邮件服务（QQ/163）
- [ ] **3.2.2** 实现邮件发送基础类
- [ ] **3.2.3** 实现异步邮件发送（asyncio）
- [ ] **3.2.4** 实现邮件发送日志和重试

#### 3.3 邮件模板系统
- [ ] **3.3.1** 配置 Jinja2 模板引擎
- [ ] **3.3.2** 设计 HTML 邮件模板
- [ ] **3.3.3** 设计纯文本邮件模板
- [ ] **3.3.4** 实现模板渲染服务

#### 3.4 晨报内容生成
- [ ] **3.4.1** 创建 ReportGenerator 服务
- [ ] **3.4.2** 实现昨日行情数据获取
- [ ] **3.4.3** 实现今日开盘数据获取
- [ ] **3.4.4** 实现技术分析摘要生成
- [ ] **3.4.5** 实现 AI 分析说明生成
- [ ] **3.4.6** 实现多股票合并报告

#### 3.5 新闻数据采集
- [ ] **3.5.1** 实现股票新闻爬虫
- [ ] **3.5.2** 实现新闻分类和清洗
- [ ] **3.5.3** 实现新闻热度评分
- [ ] **3.5.4** 配置新闻定时更新任务

#### 3.6 定时推送任务
- [ ] **3.6.1** 配置 APScheduler 定时任务（9:30）
- [ ] **3.6.2** 实现批量邮件分发逻辑
- [ ] **3.6.3** 实现推送任务异常处理
- [ ] **3.6.4** 配置节假日过滤（A股交易日判断）

---

### Phase 4: 用户系统与完善（第9-10周）

#### 4.1 用户认证
- [ ] **4.1.1** 实现用户注册接口
- [ ] **4.1.2** 实现用户登录接口（JWT）
- [ ] **4.1.3** 实现密码重置功能
- [ ] **4.1.4** 实现用户权限管理

#### 4.2 用户界面
- [ ] **4.2.1** 创建登录/注册页面
- [ ] **4.2.2** 创建个人中心页面
- [ ] **4.2.3** 实现用户资料管理

#### 4.3 性能优化
- [ ] **4.3.1** 实现 Redis 缓存策略
- [ ] **4.3.2** 实现数据库查询优化
- [ ] **4.3.3** 实现 API 响应缓存

#### 4.4 测试与部署
- [ ] **4.4.1** 编写单元测试（覆盖率>80%）
- [ ] **4.4.2** 编写集成测试
- [ ] **4.4.3** 编写 Dockerfile 生产版本
- [ ] **4.4.4** 配置 Nginx 反向代理
- [ ] **4.4.5** 编写部署脚本
- [ ] **4.4.6** 完善项目文档

---

## 八、数据库模型设计（新增）

### 8.1 资金流向数据模型

```python
class CapitalFlow(BaseModel):
    """个股资金流向"""
    __tablename__ = "capital_flows"

    id: int
    stock_code: str           # 股票代码
    trade_date: date          # 交易日期

    # 主力资金
    main_inflow: float        # 主力流入
    main_outflow: float       # 主力流出
    main_net: float           # 主力净流入

    # 散户资金
    retail_inflow: float
    retail_outflow: float
    retail_net: float

    # 单量分布
    large_order_net: float    # 大单净流入
    medium_order_net: float   # 中单净流入
    small_order_net: float    # 小单净流入

    # 累计流向
    net_1d: float
    net_3d: float
    net_5d: float
    net_10d: float
    net_20d: float

    # 资金强度
    intensity: float          # 资金强度 = 净流入 / 成交额

    created_at: datetime
```

### 8.2 板块数据模型

```python
class Sector(BaseModel):
    """板块信息"""
    __tablename__ = "sectors"

    id: int
    sector_code: str          # 板块代码
    sector_name: str          # 板块名称
    sector_type: str          # 板块类型：industry/concept/region
    parent_code: str          # 父板块代码（可选）
    component_stocks: list    # 成分股列表

class SectorDaily(BaseModel):
    """板块日线数据"""
    __tablename__ = "sector_daily"

    id: int
    sector_code: str
    trade_date: date

    open_price: float
    high_price: float
    low_price: float
    close_price: float
    change_pct: float

    volume: float
    turnover: float           # 成交额
    turnover_rate: float      # 换手率
    volume_ratio: float       # 量比

    # 板块内个股统计
    up_count: int
    down_count: int
    limit_up_count: int
    limit_down_count: int

    # 热度指标
    heat_score: float

class SectorFlow(BaseModel):
    """板块资金流向"""
    __tablename__ = "sector_flows"

    id: int
    sector_code: str
    trade_date: date

    net_inflow: float         # 净流入
    main_net: float           # 主力净流入

    net_1d: float
    net_5d: float
    net_10d: float
    net_20d: float
```

### 8.3 事件数据模型

```python
class Event(BaseModel):
    """事件信息"""
    __tablename__ = "events"

    id: int
    event_id: str             # 事件唯一ID
    event_type: str           # 类型：POLICY/GEOPOLITICAL/ECONOMIC/INDUSTRY/COMPANY

    title: str
    content: text
    summary: str              # 摘要

    source: str               # 来源
    source_url: str
    publish_time: datetime

    # 影响范围
    affected_sectors: list    # 影响板块
    affected_stocks: list     # 影响个股

    # 分析结果
    impact_level: str         # HIGH/MEDIUM/LOW
    sentiment: str            # POSITIVE/NEGATIVE/NEUTRAL
    expected_duration: str    # 预期持续时间

    # 关联事件
    related_events: list      # 相关事件ID

    created_at: datetime
```

### 8.4 策略与回测数据模型

```python
class Strategy(BaseModel):
    """策略配置"""
    __tablename__ = "strategies"

    id: int
    user_id: int

    name: str
    strategy_type: str        # ma_cross/breakout/capital_flow/event_driven/multi_factor
    description: str

    # 策略参数（JSON）
    parameters: dict

    # 风控参数
    stop_loss: float          # 止损比例
    take_profit: float        # 止盈比例
    max_position: float       # 最大仓位

    is_active: bool
    created_at: datetime

class BacktestResult(BaseModel):
    """回测结果"""
    __tablename__ = "backtest_results"

    id: int
    strategy_id: int

    # 回测参数
    start_date: date
    end_date: date
    stock_codes: list
    initial_capital: float

    # 绩效指标
    total_return: float       # 总收益率
    annualized_return: float  # 年化收益率
    max_drawdown: float       # 最大回撤
    sharpe_ratio: float       # 夏普比率
    sortino_ratio: float      # 索提诺比率
    win_rate: float           # 胜率
    profit_loss_ratio: float  # 盈亏比

    # 交易统计
    total_trades: int
    winning_trades: int
    losing_trades: int
    avg_profit: float
    avg_loss: float

    # 详细数据（存储JSON或关联表）
    equity_curve: list        # 权益曲线
    trades: list              # 交易记录
    monthly_returns: dict     # 月度收益

    created_at: datetime
```

---

## 九、关键时间点

| 里程碑 | 时间 | 交付物 |
|--------|------|--------|
| Phase 1 完成 | 第2周末 | 基础框架可用，API可访问 |
| Phase 2 完成 | 第5周末 | 股票分析系统可用，可看K线图 |
| Phase 3 完成 | 第8周末 | 邮件推送可用，每日自动收报 |
| Phase 4 完成 | 第10周末 | 完整系统上线 |

---

## 十、环境变量配置

```bash
# 数据库
DATABASE_URL=postgresql://user:pass@localhost/stock_db
REDIS_URL=redis://localhost:6379/0

# API Keys
CLAUDE_API_KEY=your_key_here

# 邮件配置（QQ邮箱示例）
SMTP_HOST=smtp.qq.com
SMTP_PORT=587
SMTP_USER=your_qq@qq.com
SMTP_PASSWORD=your_authorization_code
EMAIL_FROM_NAME=股票晨报

# 或者使用163邮箱
# SMTP_HOST=smtp.163.com
# SMTP_PORT=587
# SMTP_USER=your_email@163.com
# SMTP_PASSWORD=your_authorization_code

# 其他
DEBUG=true
LOG_LEVEL=info
```

### 国内邮箱 SMTP 配置说明

#### QQ邮箱
1. 登录 QQ邮箱 → 设置 → 账户
2. 开启 "SMTP服务"
3. 获取 **授权码**（不是登录密码）
4. SMTP服务器：`smtp.qq.com:587`

#### 163邮箱
1. 登录 163邮箱 → 设置 → POP3/SMTP/IMAP
2. 开启 "SMTP服务"
3. 获取 **授权码**
4. SMTP服务器：`smtp.163.com:587`

### 轻量级架构说明

为了降低资源占用，本方案采用以下简化：
- ✅ 使用 **APScheduler** 代替 Celery（无需独立worker进程）
- ✅ 使用 **PostgreSQL** 存储所有数据（包括时序数据，不另装ClickHouse）
- ✅ 只缓存 **关注股票** 的数据（非全市场）
- ✅ 内存占用预估：**< 1GB**

---

## 十一、下一步行动

1. **确认简化后的方案**：是否满意这个精简版本？
2. **开始 Phase 1.1**：我可以立即开始搭建基础框架
3. **先做技术验证**：验证 AKShare 数据获取 + 邮件发送

**总计约 10 周（2.5个月）**，比原计划的 20 周缩短一半！

---

*计划书版本: v3.0*
*创建日期: 2026-07-24*
*更新记录:
  - v3.0 (2026-07-27): 新增深度分析模块（资金流向、板块热点、事件催化、板块共振、量价配合、策略回测）
  - v2.0 (2026-07-24): 简化方案，移除知识库和大佬经验模块
  - v1.1 (2026-07-24): 添加详细任务清单
  - v1.0 (2026-07-24): 初始版本*
