<template>
  <div class="profile">
    <el-header class="header">
      <div class="logo" @click="$router.push('/')">
        <el-icon><TrendCharts /></el-icon>
        <span>股票数据分析平台</span>
      </div>
      <div class="nav">
        <router-link to="/stocks">股票列表</router-link>
        <router-link to="/subscriptions">我的订阅</router-link>
        <router-link to="/profile" class="active">个人中心</router-link>
      </div>
    </el-header>

    <el-main class="main">
      <el-row :gutter="20">
        <!-- 左侧：用户信息 -->
        <el-col :span="8">
          <el-card class="user-card">
            <template #header>
              <span>基本信息</span>
            </template>

            <div class="user-info">
              <el-avatar :size="80" :icon="UserFilled" />
              <h3>{{ userStore.userNickname }}</h3>
              <p class="email">{{ userStore.userEmail }}</p>
            </div>

            <el-divider />

            <el-form :model="profileForm" label-width="80px">
              <el-form-item label="昵称">
                <el-input v-model="profileForm.nickname" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="updateProfile">保存修改</el-button>
              </el-form-item>
            </el-form>

            <el-divider />

            <el-button type="danger" plain @click="handleLogout">退出登录</el-button>
          </el-card>
        </el-col>

        <!-- 右侧：邮箱设置 -->
        <el-col :span="16">
          <el-card class="settings-card">
            <template #header>
              <span>邮件推送设置</span>
            </template>

            <el-form :model="emailForm" label-width="120px">
              <el-form-item label="接收邮箱">
                <el-input
                  v-model="emailForm.email"
                  placeholder="请输入接收晨报的邮箱"
                />
              </el-form-item>

              <el-form-item label="启用推送">
                <el-switch
                  v-model="emailForm.email_enabled"
                  active-text="开启"
                  inactive-text="关闭"
                />
              </el-form-item>

              <el-form-item label="推送时间">
                <el-time-select
                  v-model="emailForm.push_time"
                  start="09:00"
                  step="00:30"
                  end="15:00"
                  placeholder="选择时间"
                />
              </el-form-item>

              <el-form-item>
                <el-button type="primary" @click="saveEmailSettings">
                  保存设置
                </el-button>
              </el-form-item>
            </el-form>

            <el-divider />

            <div class="tips">
              <h4>📧 邮件推送说明</h4>
              <ul>
                <li>每日 {{ emailForm.push_time || '09:30' }} 自动推送关注股票的晨报</li>
                <li>晨报包含：行情回顾、技术分析、AI解读、相关新闻</li>
                <li>非交易日（周末/节假日）不会推送</li>
                <li>如需更改发件邮箱配置，请联系管理员</li>
              </ul>
            </div>
          </el-card>

          <el-card class="stats-card" style="margin-top: 20px;">
            <template #header>
              <span>订阅统计</span>
            </template>

            <el-row :gutter="20">
              <el-col :span="8">
                <div class="stat-item">
                  <div class="stat-value">{{ subscriptionStore.subscriptions.length }}</div>
                  <div class="stat-label">关注股票</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="stat-item">
                  <div class="stat-value">{{ subscriptionStore.maxLimit }}</div>
                  <div class="stat-label">最大限制</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="stat-item">
                  <div class="stat-value">{{ emailForm.email_enabled ? '开启' : '关闭' }}</div>
                  <div class="stat-label">推送状态</div>
                </div>
              </el-col>
            </el-row>

            <el-button
              type="primary"
              style="margin-top: 20px"
              @click="$router.push('/subscriptions')"
            >
              管理订阅
            </el-button>
          </el-card>
        </el-col>
      </el-row>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { UserFilled } from '@element-plus/icons-vue'
import { useUserStore } from '../stores/user'
import { useSubscriptionStore } from '../stores/subscription'
import { userApi } from '../api'

const router = useRouter()
const userStore = useUserStore()
const subscriptionStore = useSubscriptionStore()

// 表单数据
const profileForm = ref({
  nickname: userStore.userInfo?.nickname || '',
})

const emailForm = ref({
  email: '',
  email_enabled: true,
  push_time: '09:30',
})

// 获取邮箱设置
const fetchEmailSettings = async () => {
  try {
    const res = await userApi.getEmailSettings()
    emailForm.value = {
      email: res.data.email || userStore.userEmail,
      email_enabled: res.data.email_enabled,
      push_time: res.data.push_time,
    }
  } catch (error) {
    console.error('获取邮箱设置失败:', error)
  }
}

// 更新个人资料
const updateProfile = async () => {
  const result = await userStore.updateProfile(profileForm.value)
  if (result.success) {
    ElMessage.success('个人资料已更新')
  } else {
    ElMessage.error(result.message)
  }
}

// 保存邮箱设置
const saveEmailSettings = async () => {
  try {
    await userApi.updateEmailSettings(emailForm.value)
    ElMessage.success('邮箱设置已保存')
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '保存失败')
  }
}

// 退出登录
const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      type: 'warning',
    })
    userStore.logout()
    router.push('/login')
    ElMessage.success('已退出登录')
  } catch (error) {
    // 取消退出
  }
}

// 初始化
onMounted(() => {
  subscriptionStore.fetchSubscriptions()
  fetchEmailSettings()
})
</script>

<style scoped>
.profile {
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

.user-card {
  text-align: center;
}

.user-info {
  padding: 20px 0;
}

.user-info h3 {
  margin: 15px 0 5px;
}

.user-info .email {
  color: #909399;
  font-size: 14px;
}

.settings-card .tips {
  background: #f5f7fa;
  padding: 15px;
  border-radius: 4px;
}

.settings-card .tips h4 {
  margin: 0 0 10px;
  color: #409eff;
}

.settings-card .tips ul {
  margin: 0;
  padding-left: 20px;
  color: #606266;
  font-size: 14px;
}

.settings-card .tips li {
  margin: 5px 0;
}

.stats-card .stat-item {
  text-align: center;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 4px;
}

.stats-card .stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #409eff;
}

.stats-card .stat-label {
  margin-top: 5px;
  color: #606266;
  font-size: 14px;
}
</style>
