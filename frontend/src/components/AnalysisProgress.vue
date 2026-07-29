<template>
  <div class="analysis-progress" v-if="visible">
    <div class="progress-header">
      <span class="title">AI 多智能体分析中</span>
      <span class="step">{{ currentStep }}</span>
    </div>
    <el-progress :percentage="percentage" :status="status" />
    <div class="steps">
      <div
        v-for="(step, index) in steps"
        :key="step"
        class="step-item"
        :class="{ active: index <= activeIndex, completed: index < activeIndex }"
      >
        <el-icon v-if="index < activeIndex"><Check /></el-icon>
        <el-icon v-else-if="index === activeIndex"><Loading /></el-icon>
        <span v-else class="dot"></span>
        <span class="label">{{ step }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  visible: { type: Boolean, default: false },
  currentStep: { type: String, default: '' },
  status: { type: String, default: '' },
})

const steps = [
  '初始化',
  '分析师团队',
  '研究团队',
  '风险管理团队',
  '投资组合经理',
  '完成',
]

const stepMap = {
  '初始化': 0,
  '分析师团队': 1,
  '研究团队': 2,
  '风险管理团队': 3,
  '投资组合经理': 4,
  '': 5,
}

const activeIndex = computed(() => stepMap[props.currentStep] ?? 0)

const percentage = computed(() => {
  if (props.status === 'completed') return 100
  return Math.min(95, activeIndex.value * 20)
})
</script>

<style scoped>
.analysis-progress {
  padding: 20px;
  background: #fff;
  border-radius: 8px;
  margin-bottom: 20px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 15px;
}

.title {
  font-weight: bold;
  color: #303133;
}

.step {
  color: #409eff;
  font-size: 14px;
}

.steps {
  display: flex;
  justify-content: space-between;
  margin-top: 20px;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #909399;
  font-size: 13px;
}

.step-item.active {
  color: #409eff;
}

.step-item.completed {
  color: #67c23a;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #dcdfe6;
}
</style>
