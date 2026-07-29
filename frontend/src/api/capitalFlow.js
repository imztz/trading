import api from './index'

export const capitalFlowApi = {
  getStockFlow: (code, days = 20) => api.get(`/capital-flow/stock/${code}`, { params: { days } }),
  getSectorRanking: (type = 'industry', topN = 20) => api.get('/capital-flow/sector/ranking', { params: { sector_type: type, top_n: topN } }),
  getSectorFlow: (code, period = '1m') => api.get(`/capital-flow/sector/${code}`, { params: { period } }),
}
