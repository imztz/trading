<template>
  <div class="subscriptions">
    <el-header class="header">
      <div class="logo" @click="$router.push('/')">
        <el-icon><TrendCharts /></el-icon>
        <span>股票数据分析平台</span>
      </div>
      <div class="nav">
        <router-link to="/stocks">股票列表</router-link>
        <router-link to="/subscriptions" class="active">我的订阅</router-link>
        <router-link to="/profile">个人中心</router-link>
      </div>
    </el-header>

    <el-main class="main">
      <div class="page-header">
        <h2>我的订阅</h2>
        <p class="subtitle">
          已订阅 {{ subscriptions.length }}/{{ maxLimit }} 只股票
        </p>
      </div>

      <!-- 订阅列表 -->
      <el-empty v-if="!subscriptions.length" description="暂无订阅股票">
        <el-button type="primary" @click="$router.push('/stocks')">
          去添加
        </el-button>
      </el-empty>

      <el-row :gutter="20" v-else>
        <el-col :span="8" v-for="item in subscriptions" :key="item.id">
          <el-card class="subscription-card" shadow="hover">
            <div class="stock-header">
              <div class="stock-info">
                <h3>{{ item.stock_name }}</h3>
                <span class="code">{{ item.stock_code }}</span>
              </div>
              <el-switch
                v-model="item.push_enabled"
                @change="(val) => updateSubscription(item.id, { push_enabled: val })"
              />
            </div>

            <div class="push-settings">
              <span class="label">推送时间：</span>
              <el-time-select
                v-model="item.push_time"
                :max-time="'15:00'"
                placeholder="选择时间"
                start="09:00"
                step="00:30"
                end="15:00"
                size="small"
                @change="(val) => updateSubscription(item.id, { push_time: val })"
              />
            </div>

            <div class="card-actions">
              <el-button
                type="primary"
                link
                @click="viewAnalysis(item.stock_code)"
              >
                查看分析
              </el-button>
              <el-button
                type="danger"
                link
                @click="removeSubscription(item.id)"
              >
                取消订阅
              </el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 邮箱设置 -->
      <el-card class="email-settings" v-if="subscriptions.length">
        <template #header>
          <span>邮件推送设置</span>
        </template>
        <el-form :model="emailSettings" label-width="120px">
          <el-form-item label="接收邮箱">
            <el-input v-model="emailSettings.email" placeholder="请输入邮箱" />
          </el-form-item>
          <el-form-item label="启用推送">
            <el-switch v-model="emailSettings.email_enabled" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveEmailSettings">保存设置</el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { subscriptionApi, userApi } from '../api'

const router = useRouter()

// 数据
const subscriptions = ref([])
const maxLimit = ref(10)
const emailSettings = ref({
  email: '',
  email_enabled: true,
})

// 获取订阅列表
const fetchSubscriptions = async () => {
  try {
    const res = await subscriptionApi.getSubscriptions()
    subscriptions.value = res.data.items
    maxLimit.value = res.data.max_limit
  } catch (error) {
    ElMessage.error('获取订阅列表失败')
  }
}

// 获取邮箱设置
const fetchEmailSettings = async () => {
  try {
    const res = await userApi.getEmailSettings()
    emailSettings.value = res.data
  } catch (error) {
    console.error('获取邮箱设置失败:', error)
  }
}

// 更新订阅
const updateSubscription = async (id, data) => {
  try {
    await subscriptionApi.updateSubscription(id, data)
    ElMessage.success('更新成功')
  } catch (error) {
    ElMessage.error('更新失败')
    fetchSubscriptions() // 刷新数据
  }
}

// 取消订阅
const removeSubscription = async (id) => {
  try {
    await ElMessageBox.confirm('确定要取消订阅吗？', '提示', {
      type: 'warning',
    })
    await subscriptionApi.deleteSubscription(id)
    ElMessage.success('取消订阅成功')
    fetchSubscriptions()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('取消订阅失败')
    }
  }
}

// 查看分析
const viewAnalysis = (code) => {
  router.push(`/stocks/${code}`)
}

// 保存邮箱设置
const saveEmailSettings = async () => {
  try {
    await userApi.updateEmailSettings(emailSettings.value)
    ElMessage.success('保存成功')
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

// 初始化
onMounted(() => {
  fetchSubscriptions()
  fetchEmailSettings()
})
</script>

<style scoped>
.subscriptions {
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

.nav a.active,
.nav a:hover {
  color: #409eff;
}

.main {
  padding: 20px 40px;
}

.page-header {
  margin-bottom: 20px;
}

.subtitle {
  color: #909399;
  margin-top: 5px;
}

.subscription-card {
  margin-bottom: 20px;
}

.stock-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.stock-info h3 {
  margin: 0;
  font-size: 18px;
}

.code {
  color: #909399;
  font-size: 14px;
}

.push-settings {
  display: flex;
  align-items: center;
  margin-bottom: 15px;
}

.push-settings .label {
  color: #606266;
  margin-right: 10px;
}

.card-actions {
  display: flex;
  justify-content: space-between;
  border-top: 1px solid #ebeef5;
  padding-top: 15px;
}

.email-settings {
  margin-top: 30px;
}
</style>
