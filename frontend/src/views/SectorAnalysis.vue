<template>
  <div class="sector-analysis-page">
    <el-page-header title="板块分析" @back="$router.back()" />

    <el-row :gutter="20" class="mt-4">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>热点板块</span>
          </template>
          <el-table :data="hotSectors" v-loading="loading" size="small">
            <el-table-column prop="sector_code" label="板块代码" />
            <el-table-column prop="avg_heat_score" label="热度分">
              <template #default="{ row }">
                <el-progress :percentage="Math.min(row.avg_heat_score, 100)" :color="getHeatColor" />
              </template>
            </el-table-column>
            <el-table-column prop="hot_days" label="持续天数" width="90" />
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <span>板块轮动</span>
          </template>
          <div v-if="rotationData">
            <div class="rotation-section">
              <h4>资金流入板块</h4>
              <el-tag v-for="item in rotationData.rising_sectors" :key="item.sector_code" class="mr-2" type="danger">
                {{ item.sector_code }}
              </el-tag>
            </div>
            <div class="rotation-section mt-3">
              <h4>资金流出板块</h4>
              <el-tag v-for="item in rotationData.falling_sectors" :key="item.sector_code" class="mr-2" type="success">
                {{ item.sector_code }}
              </el-tag>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-4">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>板块共振分析</span>
              <el-input v-model="focusSector" placeholder="输入板块代码" style="width: 200px" @keyup.enter="fetchResonance">
                <template #append>
                  <el-button @click="fetchResonance">分析</el-button>
                </template>
              </el-input>
            </div>
          </template>

          <div v-if="resonanceData.focus_sector" class="resonance-data">
            <el-alert :title="`关注板块: ${resonanceData.focus_sector} ${resonanceData.is_leader ? '(龙头)' : ''}`" :type="resonanceData.is_leader ? 'success' : 'info'" />
            <div class="resonance-list mt-3">
              <h4>共振板块</h4>
              <el-row :gutter="10">
                <el-col :span="4" v-for="item in resonanceData.resonance_sectors" :key="item.sector_code">
                  <div class="resonance-item" :class="resonanceData.resonance_type === 'UP' ? 'up' : 'down'">
                    <div class="code">{{ item.sector_code }}</div>
                    <div class="change">{{ item.change_percent > 0 ? '+' : '' }}{{ item.change_percent }}%</div>
                  </div>
                </el-col>
              </el-row>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { sectorApi } from '../api/sector'

const hotSectors = ref([])
const rotationData = ref(null)
const resonanceData = ref({})
const focusSector = ref('')
const loading = ref(false)

const fetchHotSectors = async () => {
  loading.value = true
  try {
    const res = await sectorApi.getHotSectors()
    hotSectors.value = res
  } finally {
    loading.value = false
  }
}

const fetchRotation = async () => {
  const res = await sectorApi.getRotation()
  rotationData.value = res
}

const fetchResonance = async () => {
  if (!focusSector.value) return
  const res = await sectorApi.getResonance(focusSector.value)
  resonanceData.value = res
}

const getHeatColor = (percentage) => {
  if (percentage < 50) return '#67c23a'
  if (percentage < 70) return '#e6a23c'
  return '#f56c6c'
}

onMounted(() => {
  fetchHotSectors()
  fetchRotation()
})
</script>

<style scoped>
.sector-analysis-page {
  padding: 20px;
}

.rotation-section h4 {
  margin-bottom: 10px;
  color: #606266;
}

.resonance-item {
  padding: 10px;
  text-align: center;
  border-radius: 4px;
  background: #f5f7fa;
}

.resonance-item.up {
  background: #fef0f0;
  color: #f56c6c;
}

.resonance-item.down {
  background: #f0f9ff;
  color: #409eff;
}

.resonance-item .code {
  font-weight: bold;
  margin-bottom: 5px;
}

.mt-4 {
  margin-top: 20px;
}

.mt-3 {
  margin-top: 15px;
}

.mr-2 {
  margin-right: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
