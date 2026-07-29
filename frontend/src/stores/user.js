/**
 * 用户状态管理 (Pinia)
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { userApi } from '../api'

export const useUserStore = defineStore('user', () => {
  // State
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)
  const loading = ref(false)

  // Getters
  const isLoggedIn = computed(() => !!token.value && !!userInfo.value)
  const userEmail = computed(() => userInfo.value?.email || '')
  const userNickname = computed(() => userInfo.value?.nickname || '用户')

  // Actions
  async function login(credentials) {
    loading.value = true
    try {
      const res = await userApi.login(credentials)
      token.value = res.data.access_token
      localStorage.setItem('token', token.value)

      // 获取用户信息
      await fetchUserInfo()
      return { success: true }
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.detail || '登录失败'
      }
    } finally {
      loading.value = false
    }
  }

  async function register(userData) {
    loading.value = true
    try {
      await userApi.register(userData)
      return { success: true }
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.detail || '注册失败'
      }
    } finally {
      loading.value = false
    }
  }

  async function fetchUserInfo() {
    if (!token.value) return

    try {
      const res = await userApi.getProfile()
      userInfo.value = res.data
    } catch (error) {
      console.error('获取用户信息失败:', error)
      // Token 可能已过期
      if (error.response?.status === 401) {
        logout()
      }
    }
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
  }

  async function updateProfile(data) {
    try {
      const res = await userApi.updateProfile(data)
      userInfo.value = res.data
      return { success: true }
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.detail || '更新失败'
      }
    }
  }

  // 初始化时获取用户信息
  if (token.value) {
    fetchUserInfo()
  }

  return {
    token,
    userInfo,
    loading,
    isLoggedIn,
    userEmail,
    userNickname,
    login,
    register,
    logout,
    fetchUserInfo,
    updateProfile,
  }
})
