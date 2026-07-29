import api from './index'

export const eventApi = {
  getRecentEvents: (params = {}) => api.get('/events/recent', { params }),
  getEventImpact: (eventId) => api.get(`/events/impact/${eventId}`),
  getSectorEvents: (code, days = 30) => api.get(`/events/sector/${code}`, { params: { days } }),
  getStockImpact: (eventId, stockCode) => api.get(`/events/stock-impact/${eventId}/${stockCode}`),
  getPolicyEvents: () => api.get('/events/policy'),
  getGeopoliticalEvents: () => api.get('/events/geopolitical'),
}
