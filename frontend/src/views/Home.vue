<template>
  <div class="home">
    <!-- 顶部导航 -->
    <el-header class="header">
      <div class="logo">
        <el-icon><TrendCharts /></el-icon>
        <span>股票数据分析平台</span>
      </div>
      <div class="nav">
        <router-link to="/stocks">股票列表</router-link>
        <router-link to="/capital-flow">资金流向</router-link>
        <router-link to="/sector-analysis">板块分析</router-link>
        <router-link to="/events">事件监控</router-link>
        <router-link to="/backtest">策略回测</router-link>
        <router-link to="/subscriptions">我的订阅</router-link>
        <router-link to="/profile">个人中心</router-link>
      </div>
    </el-header>

    <!-- 主内容 -->
    <el-main class="main">
      <div class="hero">
        <h1>智能股票分析平台</h1>
        <p>专业的技术分析 + AI智能解读 + 每日邮件晨报</p>
        <div class="actions">
          <el-button type="primary" size="large" @click="$router.push('/stocks')">
            浏览股票
          </el-button>
          <el-button size="large" @click="$router.push('/subscriptions')">
            我的订阅
          </el-button>
        </div>
      </div>

      <!-- 功能介绍 -->
      <div class="features">
        <el-row :gutter="20">
          <el-col :span="6">
            <div class="feature-card" @click="$router.push('/capital-flow')">
              <el-icon><Money /></el-icon>
              <h3>资金流向</h3>
              <p>主力/散户/大单资金流向分析</p>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="feature-card" @click="$router.push('/sector-analysis')">
              <el-icon><Histogram /></el-icon>
              <h3>板块热点</h3>
              <p>板块轮动、共振分析</p>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="feature-card" @click="$router.push('/events')">
              <el-icon><Bell /></el-icon>
              <h3>事件催化</h3>
              <p>政策/地缘政治事件跟踪</p>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="feature-card" @click="$router.push('/backtest')">
              <el-icon><TrendCharts /></el-icon>
              <h3>策略回测</h3>
              <p>多策略回测与绩效分析</p>
            </div>
          </el-col>
        </el-row>
      </div>
    </el-main>
  </div>
</template>

<script setup>
// Home page component
</script>

<style scoped>
.home {
  min-height: 100vh;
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
}

.logo .el-icon {
  font-size: 28px;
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
  padding: 60px 40px;
}

.hero {
  text-align: center;
  padding: 60px 0;
}

.hero h1 {
  font-size: 48px;
  color: #303133;
  margin-bottom: 20px;
}

.hero p {
  font-size: 20px;
  color: #606266;
  margin-bottom: 40px;
}

.actions {
  display: flex;
  gap: 20px;
  justify-content: center;
}

.features {
  margin-top: 80px;
}

.feature-card {
  background: #fff;
  padding: 40px;
  border-radius: 8px;
  text-align: center;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.feature-card .el-icon {
  font-size: 48px;
  color: #409eff;
  margin-bottom: 20px;
}

.feature-card h3 {
  font-size: 20px;
  color: #303133;
  margin-bottom: 10px;
}

.feature-card p {
  color: #606266;
  font-size: 14px;
}
</style>
