<template>
  <div class="stock-list">
    <el-header class="header">
      <div class="logo" @click="$router.push('/')">
        <el-icon><TrendCharts /></el-icon>
        <span>股票数据分析平台</span>
      </div>
      <div class="nav">
        <router-link to="/stocks" class="active">股票列表</router-link>
        <router-link to="/subscriptions">我的订阅</router-link>
        <router-link to="/profile">个人中心</router-link>
      </div>
    </el-header>

    <el-main class="main">
      <div class="page-header">
        <h2>股票列表</h2>
        <el-input
          v-model="searchKeyword"
          placeholder="搜索股票代码或名称"
          class="search-input"
          clearable
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
      </div>

      <!-- 股票表格 -->
      <el-table
        :data="stocks"
        v-loading="loading"
        style="width: 100%"
        @row-click="handleRowClick"
      >
        <el-table-column prop="code" label="代码" width="100" />
        <el-table-column prop="name" label="名称" width="120" />
        <el-table-column prop="industry" label="行业" width="120" />
        <el-table-column label="最新价" width="120">
          <template #default="{ row }">
            <span :class="getPriceClass(row.change_percent)">
              {{ formatPrice(row.price) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="涨跌幅" width="120">
          <template #default="{ row }">
            <span :class="getPriceClass(row.change_percent)">
              {{ formatChange(row.change_percent) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button
              type="primary"
              size="small"
              @click.stop="handleSubscribe(row)"
            >
              关注
            </el-button>
            <el-button
              size="small"
              @click.stop="handleView(row)"
            >
              分析
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { stockApi, subscriptionApi } from '../api'

const router = useRouter()

// 数据
const stocks = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

// 获取股票列表
const fetchStocks = async () => {
  loading.value = true
  try {
    const res = await stockApi.getStocks({
      page: currentPage.value,
      size: pageSize.value,
      keyword: searchKeyword.value,
    })
    stocks.value = res.data.items
    total.value = res.data.total
  } catch (error) {
    console.error('获取股票列表失败:', error)
    ElMessage.error('获取股票列表失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  currentPage.value = 1
  fetchStocks()
}

// 分页
const handleSizeChange = (size) => {
  pageSize.value = size
  fetchStocks()
}

const handlePageChange = (page) => {
  currentPage.value = page
  fetchStocks()
}

// 行点击
const handleRowClick = (row) => {
  router.push(`/stocks/${row.code}`)
}

// 查看分析
const handleView = (row) => {
  router.push(`/stocks/${row.code}`)
}

// 关注股票
const handleSubscribe = async (row) => {
  try {
    await subscriptionApi.addSubscription({
      stock_code: row.code,
      push_enabled: true,
    })
    ElMessage.success(`已关注 ${row.name}`)
  } catch (error) {
    console.error('关注失败:', error)
    ElMessage.error(error.response?.data?.message || '关注失败')
  }
}

// 格式化价格
const formatPrice = (price) => {
  if (!price) return '-'
  return price.toFixed(2)
}

// 格式化涨跌幅
const formatChange = (change) => {
  if (!change) return '-'
  const sign = change >= 0 ? '+' : ''
  return `${sign}${change.toFixed(2)}%`
}

// 获取价格样式类
const getPriceClass = (change) => {
  if (!change) return ''
  return change >= 0 ? 'price-up' : 'price-down'
}

// 初始化
onMounted(() => {
  fetchStocks()
})
</script>

<style scoped>
.stock-list {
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
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
}

.search-input {
  width: 300px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.price-up {
  color: #f56c6c;
}

.price-down {
  color: #67c23a;
}

:deep(.el-table__row) {
  cursor: pointer;
}
</style>
