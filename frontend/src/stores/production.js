import { defineStore } from 'pinia'
import api from '../services/api'

export const useProductionStore = defineStore('production', {
  state: () => ({
    dailyReports: {},
    loading: false,
    error: null
  }),

  actions: {
    async createProductionRun(productionData) {
      try {
        const response = await api.createProductionRun(productionData)
        return response.data
      } catch (error) {
        this.error = error.message
        throw error
      }
    },

    async getDailyReport(date) {
      try {
        const response = await api.getDailyReport(date)
        this.dailyReports[date] = response.data
        return response.data
      } catch (error) {
        this.error = error.message
        throw error
      }
    }
  }
})
