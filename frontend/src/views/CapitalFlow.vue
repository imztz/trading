<template>
  <div class="capital-flow-page">
    <el-page-header title="资金流向分析" @back="$router.back()" />

    <el-row :gutter="20" class="mt-4">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>个股资金流向</span>
              <el-input
                v-model="stockCode"
                placeholder="输入股票代码"
                style="width: 200px"
                @keyup.enter="fetchStockFlow"
              >
                <template #append>
                  <el-button @click="fetchStockFlow">查询</el-button>
                </template>
              </el-input>
            </div>
          </template>

          <div v-if="stockFlowData.has_data" class="flow-data">
            <el-row :gutter="20">
              <el-col :span="8">
                <div class="flow-item">
                  <div class="label">主力资金</div>
                  <div class="value" :class="getFlowClass(stockFlowData.main_force?.net)">
                    {{ formatAmount(stockFlowData.main_force?.net) }}
                  </div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="flow-item">
                  <div class="label">散户资金</div>
                  <div class="value" :class="getFlowClass(stockFlowData.retail?.net)">
                    {{ formatAmount(stockFlowData.retail?.net) }}
                  </div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="flow-item">
                  <div class="label">资金信号</div>
                  <el-tag :type="getSignalType(stockFlowData.signal)">
                    {{ stockFlowData.signal }}
                  </el-tag>
                </div>
              </el-col>
            </el-row>

            <el-divider />

            <div class="trend-section">
              <h4>资金流向趋势</h4>
              <div ref="trendChart" class="trend-chart"></div>
            </div>
          </div>

          <el-empty v-else description="暂无数据，请输入股票代码查询" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-4">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>板块资金流向排名</span>
          </template>

          <el-table :data="sectorRanking" v-loading="loading">
            <el-table-column prop="rank" label="排名" width="80" />
            <el-table-column prop="sector_name" label="板块名称" />
            <el-table-column prop="change_pct" label="涨跌幅">
              <template #default="{ row }">
                <span :class="row.change_pct > 0 ? 'text-red' : 'text-green'">
                  {{ row.change_pct > 0 ? '+' : '' }}{{ row.change_pct }}%
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="net_inflow" label="净流入">
              <template #default="{ row }">
                <span :class="row.net_inflow > 0 ? 'text-red' : 'text-green'">
                  {{ row.net_inflow > 0 ? '+' : '' }}{{ row.net_inflow }}亿
                </span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import { capitalFlowApi } from '../api/capitalFlow'

const stockCode = ref('')
const stockFlowData = ref({ has_data: false })
const sectorRanking = ref([])
const loading = ref(false)
const trendChart = ref(null)
let chartInstance = null

const fetchStockFlow = async () => {
  if (!stockCode.value) return
  loading.value = true
  try {
    const res = await capitalFlowApi.getStockFlow(stockCode.value)
    stockFlowData.value = res
    if (res.has_data) {
      initTrendChart(res.trend)
    }
  } finally {
    loading.value = false
  }
}

const fetchSectorRanking = async () => {
  const res = await capitalFlowApi.getSectorRanking()
  sectorRanking.value = res
}

const initTrendChart = (trendData) => {
  if (!trendChart.value) return

  if (chartInstance) {
    chartInstance.dispose()
  }

  chartInstance = echarts.init(trendChart.value)

  const option = {
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: ['1日', '3日', '5日', '10日', '20日']
    },
    yAxis: {
      type: 'value',
      name: '净流入(万元)'
    },
    series: [{
      data: [
        trendData['1d'],
        trendData['3d'],
        trendData['5d'],
        trendData['10d'],
        trendData['20d']
      ],
      type: 'bar',
      itemStyle: {
        color: (params) => params.value > 0 ? '#ef4444' : '#22c55e'
      }
    }]
  }

  chartInstance.setOption(option)
}

const formatAmount = (val) => {
  if (!val) return '-'
  const num = Number(val) / 10000
  return `${num > 0 ? '+' : ''}${num.toFixed(2)}万`
}

const getFlowClass = (val) => {
  if (!val) return ''
  return Number(val) > 0 ? 'text-red' : 'text-green'
}

const getSignalType = (signal) => {
  if (!signal) return 'info'
  if (signal.includes('INFLOW')) return 'danger'
  if (signal.includes('OUTFLOW')) return 'success'
  return 'info'
}

onMounted(() => {
  fetchSectorRanking()
})

onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
  }
})
</script>

<style scoped>
.capital-flow-page {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.flow-data {
  padding: 20px 0;
}

.flow-item {
  text-align: center;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
}

.flow-item .label {
  color: #606266;
  margin-bottom: 10px;
}

.flow-item .value {
  font-size: 24px;
  font-weight: bold;
}

.trend-section {
  margin-top: 20px;
}

.trend-chart {
  height: 300px;
  margin-top: 10px;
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
