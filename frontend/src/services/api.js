import axios from 'axios'

const apiClient = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    'Content-Type': 'application/json'
  }
})

export default {
  // Products
  getProducts() {
    return apiClient.get('/products')
  },
  createProduct(data) {
    return apiClient.post('/products', data)
  },
  updateProduct(id, data) {
    return apiClient.patch(`/products/${id}`, data)
  },
  deleteProduct(id) {
    return apiClient.delete(`/products/${id}`)
  },

  // Batches
  getBatches() {
    return apiClient.get('/batches')
  },
  getActiveBatch() {
    return apiClient.get('/batches/active')
  },
  createBatch(data) {
    return apiClient.post('/batches', data)
  },
  closeBatch(id) {
    return apiClient.post(`/batches/${id}/close`)
  },
  getBatchStatistics(id) {
    return apiClient.get(`/batches/${id}/statistics`)
  },

  // Production
  createProductionRun(data) {
    return apiClient.post('/production', data)
  },
  getDailyReport(date) {
    return apiClient.get(`/production/daily/${date}`)
  },
  getAnalytics(params) {
    return apiClient.get('/production/analytics/daily', { params })
  },
  getFinancialSummary(params) {
    return apiClient.get('/production/analytics/financial', { params })
  },
  getProductStock(productId) {
    return apiClient.get(`/production/stock/${productId}`)
  },
  
  // Settings
  getProductionSettings() {
    return apiClient.get('/settings/production')
  },
  updateProductionSettings(data) {
    return apiClient.patch('/settings/production', data)
  },
  
  // Services
  getServices(params) {
    return apiClient.get('/services', { params })
  },
  getServicesSummary(params) {
    return apiClient.get('/services/summary', { params })
  },
  createService(data) {
    return apiClient.post('/services', data)
  },
  updateService(id, data) {
    return apiClient.patch(`/services/${id}`, data)
  },
  deleteService(id) {
    return apiClient.delete(`/services/${id}`)
  },
  
  // Other Expenses
  getOtherExpenses(params) {
    return apiClient.get('/other-expenses', { params })
  },
  getOtherExpensesSummary(params) {
    return apiClient.get('/other-expenses/summary', { params })
  },
  createOtherExpense(data) {
    return apiClient.post('/other-expenses', data)
  },
  updateOtherExpense(id, data) {
    return apiClient.patch(`/other-expenses/${id}`, data)
  },
  deleteOtherExpense(id) {
    return apiClient.delete(`/other-expenses/${id}`)
  }
}
