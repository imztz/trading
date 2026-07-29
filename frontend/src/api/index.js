/**
 * API 客户端
 */
import axios from 'axios'

// 创建 axios 实例
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    // 添加认证 token
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    if (error.response?.status === 401) {
      // 未授权，清除 token 并跳转到登录页
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// 股票相关 API
export const stockApi = {
  // 获取股票列表
  getStocks: (params) => api.get('/stocks', { params }),

  // 获取股票详情
  getStock: (code) => api.get(`/stocks/${code}`),

  // 获取K线数据
  getKLine: (code, params) => api.get(`/stocks/${code}/kline`, { params }),
}

// 分析相关 API
export const analysisApi = {
  // 获取技术指标
  getIndicators: (code) => api.get(`/analysis/${code}/indicators`),

  // 获取趋势分析
  getTrend: (code) => api.get(`/analysis/${code}/trend`),

  // 获取AI分析
  getAIAnalysis: (code, forceRefresh = false) =>
    api.get(`/analysis/${code}/ai-summary`, { params: { force_refresh: forceRefresh } }),

  // 获取完整报告
  getFullReport: (code) => api.get(`/analysis/${code}/report`),

  // 获取多智能体完整分析
  getMultiAgentAnalysis: (code) => api.get(`/analysis/${code}/full`),

  // 获取分析状态
  getAnalysisStatus: (code) => api.get(`/analysis/${code}/status`),
}

// 订阅相关 API
export const subscriptionApi = {
  // 获取订阅列表
  getSubscriptions: () => api.get('/subscriptions'),

  // 添加订阅
  addSubscription: (data) => api.post('/subscriptions', data),

  // 更新订阅
  updateSubscription: (id, data) => api.put(`/subscriptions/${id}`, data),

  // 删除订阅
  deleteSubscription: (id) => api.delete(`/subscriptions/${id}`),
}

// 用户相关 API
export const userApi = {
  // 注册
  register: (data) => api.post('/auth/register', data),

  // 登录
  login: (data) => api.post('/auth/login', data),

  // 获取用户信息
  getProfile: () => api.get('/users/me'),

  // 更新用户信息
  updateProfile: (data) => api.put('/users/me', data),

  // 获取邮箱设置
  getEmailSettings: () => api.get('/users/email-settings'),

  // 更新邮箱设置
  updateEmailSettings: (data) => api.put('/users/email-settings', data),
}

export default api
