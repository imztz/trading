/**
 * 订阅状态管理 (Pinia)
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { subscriptionApi } from '../api'

export const useSubscriptionStore = defineStore('subscription', () => {
  // State
  const subscriptions = ref([])
  const loading = ref(false)
  const maxLimit = ref(10)

  // Actions
  async function fetchSubscriptions() {
    loading.value = true
    try {
      const res = await subscriptionApi.getSubscriptions()
      subscriptions.value = res.data.items
      maxLimit.value = res.data.max_limit
    } catch (error) {
      console.error('获取订阅列表失败:', error)
    } finally {
      loading.value = false
    }
  }

  async function addSubscription(stockCode) {
    try {
      await subscriptionApi.addSubscription({
        stock_code: stockCode,
        push_enabled: true,
      })
      await fetchSubscriptions()
      return { success: true }
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.detail || '关注失败'
      }
    }
  }

  async function removeSubscription(subscriptionId) {
    try {
      await subscriptionApi.deleteSubscription(subscriptionId)
      await fetchSubscriptions()
      return { success: true }
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.detail || '取消关注失败'
      }
    }
  }

  async function updateSubscription(subscriptionId, data) {
    try {
      await subscriptionApi.updateSubscription(subscriptionId, data)
      await fetchSubscriptions()
      return { success: true }
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.detail || '更新失败'
      }
    }
  }

  function isSubscribed(stockCode) {
    return subscriptions.value.some(s => s.stock_code === stockCode)
  }

  return {
    subscriptions,
    loading,
    maxLimit,
    fetchSubscriptions,
    addSubscription,
    removeSubscription,
    updateSubscription,
    isSubscribed,
  }
})
