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
  }
}
