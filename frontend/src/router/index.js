import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/Home.vue'),
    meta: { title: '首页' }
  },
  {
    path: '/stocks',
    name: 'StockList',
    component: () => import('../views/StockList.vue'),
    meta: { title: '股票列表', requiresAuth: true }
  },
  {
    path: '/stocks/:code',
    name: 'StockAnalysis',
    component: () => import('../views/StockAnalysis.vue'),
    meta: { title: '股票分析', requiresAuth: true }
  },
  {
    path: '/subscriptions',
    name: 'Subscriptions',
    component: () => import('../views/Subscriptions.vue'),
    meta: { title: '我的订阅', requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('../views/Profile.vue'),
    meta: { title: '个人中心', requiresAuth: true }
  },
  {
    path: '/capital-flow',
    name: 'CapitalFlow',
    component: () => import('../views/CapitalFlow.vue'),
    meta: { title: '资金流向', requiresAuth: true }
  },
  {
    path: '/sector-analysis',
    name: 'SectorAnalysis',
    component: () => import('../views/SectorAnalysis.vue'),
    meta: { title: '板块分析', requiresAuth: true }
  },
  {
    path: '/events',
    name: 'EventMonitor',
    component: () => import('../views/EventMonitor.vue'),
    meta: { title: '事件监控', requiresAuth: true }
  },
  {
    path: '/backtest',
    name: 'Backtest',
    component: () => import('../views/Backtest.vue'),
    meta: { title: '策略回测', requiresAuth: true }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录', guestOnly: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue'),
    meta: { title: '注册', guestOnly: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - 股票数据分析平台` : '股票数据分析平台'

  const userStore = useUserStore()

  // 如果有token但没有用户信息，尝试获取
  if (userStore.token && !userStore.userInfo) {
    await userStore.fetchUserInfo()
  }

  // 需要登录的页面
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    next('/login')
    return
  }

  // 游客专属页面（登录后不能访问）
  if (to.meta.guestOnly && userStore.isLoggedIn) {
    next('/')
    return
  }

  next()
})

export default router
