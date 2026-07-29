<template>
  <div class="event-monitor-page">
    <el-page-header title="事件监控" @back="$router.back()" />

    <el-row :gutter="20" class="mt-4">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>事件列表</span>
              <el-radio-group v-model="eventFilter" size="small" @change="fetchEvents">
                <el-radio-button label="all">全部</el-radio-button>
                <el-radio-button label="POLICY">政策</el-radio-button>
                <el-radio-button label="GEOPOLITICAL">地缘政治</el-radio-button>
                <el-radio-button label="INDUSTRY">行业</el-radio-button>
              </el-radio-group>
            </div>
          </template>

          <el-timeline>
            <el-timeline-item
              v-for="event in events"
              :key="event.event_id"
              :type="getEventType(event.impact_level)"
              :timestamp="event.publish_time"
            >
              <el-card :body-style="{ padding: '10px' }">
                <div class="event-header">
                  <h4>{{ event.title }}</h4>
                  <el-tag size="small" :type="getImpactType(event.impact_level)">
                    {{ event.impact_level }}
                  </el-tag>
                </div>
                <p class="event-content">{{ event.content }}</p>
                <div class="event-footer">
                  <el-tag size="small" effect="plain">{{ event.event_type }}</el-tag>
                  <span class="event-source">来源: {{ event.source }}</span>
                </div>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { eventApi } from '../api/event'

const events = ref([])
const eventFilter = ref('all')

const fetchEvents = async () => {
  const params = { days: 30 }
  if (eventFilter.value !== 'all') {
    params.event_type = eventFilter.value
  }
  const res = await eventApi.getRecentEvents(params)
  events.value = res
}

const getEventType = (level) => {
  if (level === 'HIGH') return 'danger'
  if (level === 'MEDIUM') return 'warning'
  return 'info'
}

const getImpactType = (level) => {
  if (level === 'HIGH') return 'danger'
  if (level === 'MEDIUM') return 'warning'
  return 'success'
}

onMounted(() => {
  fetchEvents()
})
</script>

<style scoped>
.event-monitor-page {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.event-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.event-header h4 {
  margin: 0;
  flex: 1;
}

.event-content {
  color: #606266;
  margin: 10px 0;
  line-height: 1.5;
}

.event-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.event-source {
  color: #909399;
  font-size: 12px;
}

.mt-4 {
  margin-top: 20px;
}
</style>
