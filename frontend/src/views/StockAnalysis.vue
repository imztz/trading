<template>
  <div class="stock-analysis">
    <el-header class="header">
      <div class="logo" @click="$router.push('/')">
        <el-icon><TrendCharts /></el-icon>
        <span>股票数据分析平台</span>
      </div>
      <div class="nav">
        <router-link to="/stocks">股票列表</router-link>
        <router-link to="/subscriptions">我的订阅</router-link>
        <router-link to="/profile">个人中心</router-link>
      </div>
    </el-header>

    <el-main class="main" v-loading="loading">
      <!-- 股票基本信息 -->
      <div class="stock-header" v-if="stock">
        <div class="stock-info">
          <h1>{{ stock.name }} <span class="stock-code">{{ stock.code }}</span></h1>
          <div class="stock-price">
            <span class="price" :class="getPriceClass(stock.change_percent)">
              {{ formatPrice(stock.price) }}
            </span>
            <span class="change" :class="getPriceClass(stock.change_percent)">
              {{ formatChange(stock.change_percent) }}
            </span>
          </div>
        </div>
        <div class="stock-actions">
          <el-button type="primary" @click="handleSubscribe">
            <el-icon><Star /></el-icon>
            关注
          </el-button>
          <el-button @click="refreshData">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </div>

      <!-- K线图 -->
      <el-card class="chart-card">
        <template #header>
          <div class="card-header">
            <span>K线图</span>
            <el-radio-group v-model="klinePeriod" size="small" @change="fetchKLine">
              <el-radio-button label="day">日线</el-radio-button>
              <el-radio-button label="week">周线</el-radio-button>
              <el-radio-button label="month">月线</el-radio-button>
            </el-radio-group>
          </div>
        </template>
        <div ref="klineChart" class="kline-chart"></div>
      </el-card>

      <!-- 技术指标 -->
      <el-row :gutter="20" class="indicators-row">
        <el-col :span="8">
          <el-card>
            <template #header>MACD</template>
            <div class="indicator-item">
              <span class="label">DIF:</span>
              <span class="value">{{ formatNumber(indicators?.MACD?.DIF) }}</span>
            </div>
            <div class="indicator-item">
              <span class="label">DEA:</span>
              <span class="value">{{ formatNumber(indicators?.MACD?.DEA) }}</span>
            </div>
            <div class="indicator-item">
              <span class="label">信号:</span>
              <el-tag :type="getSignalType(indicators?.MACD?.signal)" size="small">
                {{ indicators?.MACD?.signal_text || '-' }}
              </el-tag>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card>
            <template #header>KDJ</template>
            <div class="indicator-item">
              <span class="label">K:</span>
              <span class="value">{{ formatNumber(indicators?.KDJ?.K) }}</span>
            </div>
            <div class="indicator-item">
              <span class="label">D:</span>
              <span class="value">{{ formatNumber(indicators?.KDJ?.D) }}</span>
            </div>
            <div class="indicator-item">
              <span class="label">信号:</span>
              <el-tag :type="getSignalType(indicators?.KDJ?.signal)" size="small">
                {{ indicators?.KDJ?.signal_text || '-' }}
              </el-tag>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card>
            <template #header>RSI</template>
            <div class="indicator-item">
              <span class="label">RSI6:</span>
              <span class="value">{{ formatNumber(indicators?.RSI?.RSI6) }}</span>
            </div>
            <div class="indicator-item">
              <span class="label">RSI12:</span>
              <span class="value">{{ formatNumber(indicators?.RSI?.RSI12) }}</span>
            </div>
            <div class="indicator-item">
              <span class="label">信号:</span>
              <el-tag :type="getSignalType(indicators?.RSI?.signal)" size="small">
                {{ indicators?.RSI?.signal_text || '-' }}
              </el-tag>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- AI分析 -->
      <el-card class="ai-analysis-card" v-if="aiAnalysis">
        <template #header>
          <div class="card-header">
            <span><el-icon><ChatDotRound /></el-icon> AI智能分析</span>
            <el-button link @click="refreshAIAnalysis">
              <el-icon><Refresh /></el-icon>
            </el-button>
          </div>
        </template>
        <div class="ai-content">
          <p><strong>综述：</strong>{{ aiAnalysis.summary }}</p>
          <p><strong>建议：</strong>
            <el-tag :type="getSuggestionType(aiAnalysis.suggestion)" size="large">
              {{ aiAnalysis.suggestion }}
            </el-tag>
          </p>
          <p><strong>风险：</strong>{{ aiAnalysis.risk_warning }}</p>
          <p v-if="aiAnalysis.key_levels">
            <strong>关键价位：</strong>
            支撑 {{ aiAnalysis.key_levels.support || '-' }} /
            压力 {{ aiAnalysis.key_levels.resistance || '-' }}
          </p>
        </div>
      </el-card>

      <!-- 多智能体深度分析 -->
      <el-card class="multi-agent-card">
        <template #header>
          <div class="card-header">
            <span><el-icon><CPU /></el-icon> 多智能体深度分析</span>
            <el-button type="primary" @click="runMultiAgentAnalysis" :loading="analyzing">
              开始深度分析
            </el-button>
          </div>
        </template>

        <AnalysisProgress
          :visible="analyzing"
          :current-step="analysisStep"
          :status="multiAgentStatus"
        />

        <div v-if="multiAgentAnalysis" class="multi-agent-result">
          <div class="decision-header">
            <el-tag :type="getRatingType(multiAgentAnalysis.portfolio_decision?.rating)" size="large">
              {{ multiAgentAnalysis.portfolio_decision?.rating || '观望' }}
            </el-tag>
            <span class="confidence">
              置信度 {{ multiAgentAnalysis.portfolio_decision?.confidence || 50 }}%
            </span>
          </div>
          <p><strong>执行摘要：</strong>{{ multiAgentAnalysis.portfolio_decision?.summary }}</p>
          <p><strong>操作建议：</strong>{{ multiAgentAnalysis.portfolio_decision?.suggestion }}</p>
          <p><strong>风险提示：</strong>{{ multiAgentAnalysis.portfolio_decision?.risk_warning }}</p>
          <p v-if="multiAgentAnalysis.portfolio_decision?.key_levels">
            <strong>关键价位：</strong>
            支撑 {{ multiAgentAnalysis.portfolio_decision.key_levels.support || '-' }} /
            压力 {{ multiAgentAnalysis.portfolio_decision.key_levels.resistance || '-' }}
          </p>
          <p><strong>多空观点：</strong></p>
          <ul>
            <li><strong>看多：</strong>{{ multiAgentAnalysis.bull_case }}</li>
            <li><strong>看空：</strong>{{ multiAgentAnalysis.bear_case }}</li>
          </ul>
        </div>

        <AnalysisHistory :history="analysisHistory" />

        <div class="disclaimer">
          <el-alert
            title="免责声明"
            type="warning"
            :closable="false"
            description="以下分析由AI基于历史数据和技术指标生成，仅供参考，不构成投资建议。股市有风险，投资需谨慎。"
            show-icon
          />
        </div>
      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { stockApi, analysisApi, subscriptionApi } from '../api'
import AnalysisProgress from '../components/AnalysisProgress.vue'
import AnalysisHistory from '../components/AnalysisHistory.vue'

const route = useRoute()
const router = useRouter()
const stockCode = route.params.code

// 数据
const loading = ref(false)
const stock = ref(null)
const klineData = ref([])
const indicators = ref(null)
const aiAnalysis = ref(null)
const klinePeriod = ref('day')
const klineChart = ref(null)
let chart = null

// 多智能体分析
const analyzing = ref(false)
const analysisStep = ref('')
const multiAgentStatus = ref('')
const multiAgentAnalysis = ref(null)
const analysisHistory = ref([])

// 获取股票详情
const fetchStockDetail = async () => {
  try {
    const res = await stockApi.getStock(stockCode)
    stock.value = res.data
  } catch (error) {
    ElMessage.error('获取股票详情失败')
  }
}

// 获取K线数据
const fetchKLine = async () => {
  try {
    const res = await stockApi.getKLine(stockCode, {
      period: klinePeriod.value,
      limit: 100,
    })
    klineData.value = res.data
    initChart()
  } catch (error) {
    console.error('获取K线数据失败:', error)
  }
}

// 获取技术指标
const fetchIndicators = async () => {
  try {
    const res = await analysisApi.getIndicators(stockCode)
    indicators.value = res.data.indicators
  } catch (error) {
    console.error('获取技术指标失败:', error)
  }
}

// 获取AI分析
const fetchAIAnalysis = async () => {
  try {
    const res = await analysisApi.getAIAnalysis(stockCode)
    aiAnalysis.value = res.data
  } catch (error) {
    console.error('获取AI分析失败:', error)
  }
}

// 运行多智能体深度分析
const runMultiAgentAnalysis = async () => {
  analyzing.value = true
  analysisStep.value = '初始化'
  multiAgentStatus.value = ''
  multiAgentAnalysis.value = null

  try {
    const res = await analysisApi.getMultiAgentAnalysis(stockCode)
    multiAgentAnalysis.value = res.data
    analysisStep.value = ''
    multiAgentStatus.value = 'completed'
    ElMessage.success('深度分析完成')
  } catch (error) {
    ElMessage.error('深度分析失败')
    console.error('深度分析失败:', error)
  } finally {
    analyzing.value = false
  }
}

// 初始化图表
const initChart = () => {
  if (!klineChart.value) return

  if (chart) {
    chart.dispose()
  }

  chart = echarts.init(klineChart.value)

  const data = klineData.value
  const dates = data.map(item => item.date)
  const values = data.map(item => [item.open, item.close, item.low, item.high])

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
    },
    grid: {
      left: '10%',
      right: '10%',
      bottom: '15%',
    },
    xAxis: {
      type: 'category',
      data: dates,
      scale: true,
      boundaryGap: false,
      axisLine: { onZero: false },
      splitLine: { show: false },
      min: 'dataMin',
      max: 'dataMax',
    },
    yAxis: {
      scale: true,
      splitArea: { show: true },
    },
    dataZoom: [
      { type: 'inside', start: 50, end: 100 },
      { show: true, type: 'slider', top: '90%', start: 50, end: 100 },
    ],
    series: [
      {
        name: '日K',
        type: 'candlestick',
        data: values,
        itemStyle: {
          color: '#ef232a',
          color0: '#14b143',
          borderColor: '#ef232a',
          borderColor0: '#14b143',
        },
      },
    ],
  }

  chart.setOption(option)
}

// 刷新AI分析
const refreshAIAnalysis = async () => {
  loading.value = true
  try {
    const res = await analysisApi.getAIAnalysis(stockCode, true)
    aiAnalysis.value = res.data
    ElMessage.success('分析已刷新')
  } catch (error) {
    ElMessage.error('刷新失败')
  } finally {
    loading.value = false
  }
}

// 刷新所有数据
const refreshData = async () => {
  loading.value = true
  await Promise.all([
    fetchStockDetail(),
    fetchKLine(),
    fetchIndicators(),
    fetchAIAnalysis(),
  ])
  loading.value = false
  ElMessage.success('数据已刷新')
}

// 关注股票
const handleSubscribe = async () => {
  try {
    await subscriptionApi.addSubscription({
      stock_code: stockCode,
      push_enabled: true,
    })
    ElMessage.success('关注成功')
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '关注失败')
  }
}

// 格式化
const formatPrice = (price) => price ? price.toFixed(2) : '-'
const formatChange = (change) => {
  if (!change) return '-'
  return `${change >= 0 ? '+' : ''}${change.toFixed(2)}%`
}
const formatNumber = (num) => num ? num.toFixed(2) : '-'
const getPriceClass = (change) => change >= 0 ? 'price-up' : 'price-down'

const getSignalType = (signal) => {
  const map = {
    golden_cross: 'success',
    overbought: 'danger',
    oversold: 'success',
    buy: 'success',
    sell: 'danger',
  }
  return map[signal] || 'info'
}

const getSuggestionType = (suggestion) => {
  const map = { '买入': 'success', '卖出': 'danger', '关注': 'warning' }
  return map[suggestion] || 'info'
}

const getRatingType = (rating) => {
  const map = {
    '强烈买入': 'success',
    '买入': 'success',
    '观望': 'info',
    '卖出': 'danger',
    '强烈卖出': 'danger',
  }
  return map[rating] || 'info'
}

// 初始化
onMounted(() => {
  refreshData()
  window.addEventListener('resize', () => chart?.resize())
})
</script>

<style scoped>
.stock-analysis {
  min-height: 100vh;
  background: #f5f7fa;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  padding: 0 40px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  font-weight: bold;
  color: #409eff;
  cursor: pointer;
}

.nav {
  display: flex;
  gap: 30px;
}

.nav a {
  color: #606266;
  text-decoration: none;
  font-size: 14px;
}

.nav a:hover {
  color: #409eff;
}

.main {
  padding: 20px 40px;
}

.stock-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 20px;
  background: #fff;
  border-radius: 8px;
}

.stock-info h1 {
  margin: 0;
  font-size: 24px;
}

.stock-code {
  font-size: 14px;
  color: #909399;
  font-weight: normal;
}

.stock-price {
  margin-top: 10px;
}

.price {
  font-size: 32px;
  font-weight: bold;
}

.change {
  margin-left: 15px;
  font-size: 18px;
}

.price-up {
  color: #f56c6c;
}

.price-down {
  color: #67c23a;
}

.chart-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.kline-chart {
  height: 400px;
}

.indicators-row {
  margin-bottom: 20px;
}

.indicator-item {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #ebeef5;
}

.indicator-item:last-child {
  border-bottom: none;
}

.ai-analysis-card {
  margin-bottom: 20px;
}

.ai-content p {
  margin: 15px 0;
  line-height: 1.6;
}

.multi-agent-card {
  margin-bottom: 20px;
}

.multi-agent-result {
  margin-top: 20px;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
}

.decision-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 15px;
}

.confidence {
  color: #606266;
  font-size: 14px;
}

.disclaimer {
  margin-top: 20px;
}
</style>
