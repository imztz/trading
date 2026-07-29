import api from './index'

export const sectorApi = {
  getHeat: (code) => api.get(`/sectors/heat/${code}`),
  getRotation: () => api.get('/sectors/rotation'),
  getHotSectors: (days = 5, topN = 10) => api.get('/sectors/hot', { params: { days, top_n: topN } }),
  getRanking: (sortBy = 'change_percent', topN = 20) => api.get('/sectors/ranking', { params: { sort_by: sortBy, top_n: topN } }),
  getResonance: (code, days = 5) => api.get(`/sectors/resonance/${code}`, { params: { days } }),
  getChain: (industry) => api.get(`/sectors/chain/${industry}`),
  getClusters: (days = 3) => api.get('/sectors/clusters', { params: { days } }),
}
