<template>
  <div class="backtest-page">
    <el-page-header title="策略回测" @back="$router.back()" />

    <el-row :gutter="20" class="mt-4">
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>回测配置</span>
          </template>

          <el-form :model="backtestForm" label-position="top">
            <el-form-item label="选择策略">
              <el-select v-model="backtestForm.strategy_id" placeholder="选择策略">
                <el-option
                  v-for="s in strategies"
                  :key="s.id"
                  :label="s.name"
                  :value="s.id"
                />
              </el-select>
            </el-form-item>

            <el-form-item label="股票代码">
              <el-input
                v-model="backtestForm.stock_codes"
                placeholder="多个代码用逗号分隔"
              />
            </el-form-item>

            <el-form-item label="开始日期">
              <el-date-picker
                v-model="backtestForm.start_date"
                type="date"
                placeholder="选择开始日期"
                value-format="YYYY-MM-DD"
              />
            </el-form-item>

            <el-form-item label="结束日期">
              <el-date-picker
                v-model="backtestForm.end_date"
                type="date"
                placeholder="选择结束日期"
                value-format="YYYY-MM-DD"
              />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="runBacktest" :loading="running">
                运行回测
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card v-if="result">
          <template #header>
            <span>回测结果</span>
          </template>

          <el-row :gutter="20">
            <el-col :span="6">
              <div class="metric-item">
                <div class="label">总收益率</div>
                <div class="value" :class="result.total_return > 0 ? 'text-red' : 'text-green'">
                  {{ (result.total_return * 100).toFixed(2) }}%
                </div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="metric-item">
                <div class="label">年化收益</div>
                <div class="value" :class="result.annualized_return > 0 ? 'text-red' : 'text-green'">
                  {{ (result.annualized_return * 100).toFixed(2) }}%
                </div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="metric-item">
                <div class="label">最大回撤</div>
                <div class="value text-green">
                  {{ (result.max_drawdown * 100).toFixed(2) }}%
                </div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="metric-item">
                <div class="label">胜率</div>
                <div class="value">{{ (result.win_rate * 100).toFixed(2) }}%</div>
              </div>
            </el-col>
          </el-row>

          <el-divider />

          <div v-if="result.equity_curve" class="chart-container">
            <div ref="equityChart" class="chart"></div>
          </div>
        </el-card>

        <el-empty v-else description="请配置并运行回测" />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { backtestApi } from '../api/backtest'

const strategies = ref([])
const backtestForm = ref({
  strategy_id: null,
  stock_codes: '',
  start_date: '',
  end_date: ''
})
const result = ref(null)
const running = ref(false)
const equityChart = ref(null)
let chartInstance = null

const fetchStrategies = async () => {
  const res = await backtestApi.getStrategies()
  strategies.value = res
}

const runBacktest = async () => {
  running.value = true
  try {
    const params = {
      ...backtestForm.value,
      stock_codes: backtestForm.value.stock_codes.split(',').map(s => s.trim())
    }
    const res = await backtestApi.runBacktest(params)
    result.value = res
    nextTick(() => {
      initEquityChart(res.equity_curve)
    })
  } finally {
    running.value = false
  }
}

const initEquityChart = (curve) => {
  if (!equityChart.value || !curve) return

  if (chartInstance) {
    chartInstance.dispose()
  }

  chartInstance = echarts.init(equityChart.value)

  const option = {
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: curve.map(item => item.date)
    },
    yAxis: {
      type: 'value',
      name: '权益'
    },
    series: [{
      data: curve.map(item => item.portfolio_value),
      type: 'line',
      smooth: true,
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
          { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
        ])
      }
    }]
  }

  chartInstance.setOption(option)
}

onMounted(() => {
  fetchStrategies()
})

onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
  }
})
</script>

<style scoped>
.backtest-page {
  padding: 20px;
}

.metric-item {
  text-align: center;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
}

.metric-item .label {
  color: #606266;
  font-size: 14px;
  margin-bottom: 8px;
}

.metric-item .value {
  font-size: 20px;
  font-weight: bold;
}

.chart-container {
  margin-top: 20px;
}

.chart {
  height: 300px;
}

.text-red {
  color: #ef4444;
}

.text-green {
  color: #22c55e;
}

.mt-4 {
  margin-top: 20px;
}
</style>
