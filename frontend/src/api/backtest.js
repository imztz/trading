import api from './index'

export const backtestApi = {
  getStrategies: () => api.get('/backtest/strategies'),
  createStrategy: (data) => api.post('/backtest/strategies', data),
  runBacktest: (data) => api.post('/backtest/run', data),
}
