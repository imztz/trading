<template>
  <el-card class="analysis-history" v-if="history.length > 0">
    <template #header>
      <div class="card-header">
        <span>历史分析对比</span>
      </div>
    </template>
    <el-timeline>
      <el-timeline-item
        v-for="item in history"
        :key="item.id"
        :type="getRatingType(item.final_rating)"
        :timestamp="formatDate(item.analysis_date)"
      >
        <div class="history-item">
          <div class="rating-row">
            <el-tag :type="getRatingType(item.final_rating)" size="small">
              {{ item.final_rating }}
            </el-tag>
            <span class="return" :class="getReturnClass(item.actual_return)">
              {{ formatReturn(item.actual_return) }}
            </span>
          </div>
          <p class="reflection" v-if="item.reflection">{{ item.reflection }}</p>
          <p class="prices" v-if="item.entry_price || item.target_price">
            入场 {{ formatPrice(item.entry_price) }}
            <span v-if="item.target_price">/ 目标 {{ formatPrice(item.target_price) }}</span>
          </p>
        </div>
      </el-timeline-item>
    </el-timeline>
  </el-card>
</template>

<script setup>
const props = defineProps({
  history: { type: Array, default: () => [] },
})

const formatDate = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleDateString('zh-CN')
}

const formatPrice = (price) => {
  if (price === null || price === undefined) return '-'
  return price.toFixed(2)
}

const formatReturn = (value) => {
  if (value === null || value === undefined) return '待验证'
  const sign = value >= 0 ? '+' : ''
  return `实际收益 ${sign}${value.toFixed(2)}%`
}

const getReturnClass = (value) => {
  if (value === null || value === undefined) return ''
  return value >= 0 ? 'return-up' : 'return-down'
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
</script>

<style scoped>
.analysis-history {
  margin-bottom: 20px;
}

.card-header {
  font-weight: bold;
}

.history-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.rating-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.return {
  font-size: 13px;
  color: #606266;
}

.return-up {
  color: #f56c6c;
}

.return-down {
  color: #67c23a;
}

.reflection {
  margin: 0;
  font-size: 13px;
  color: #606266;
  line-height: 1.5;
}

.prices {
  margin: 0;
  font-size: 12px;
  color: #909399;
}
</style>
