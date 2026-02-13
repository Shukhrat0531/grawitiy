import { defineStore } from 'pinia'
import api from '../services/api'

export const useSettingsStore = defineStore('settings', {
  state: () => ({
    production: null,
    loading: false,
    error: null
  }),

  actions: {
    async fetchProductionSettings() {
      this.loading = true
      this.error = null
      try {
        const response = await api.getProductionSettings()
        this.production = response.data
      } catch (error) {
        console.error('Error fetching production settings:', error)
        this.error = error.message
      } finally {
        this.loading = false
      }
    },

    async updateProductionSettings(updates) {
      this.loading = true
      this.error = null
      try {
        const response = await api.updateProductionSettings(updates)
        this.production = response.data
        return response.data
      } catch (error) {
        console.error('Error updating production settings:', error)
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    }
  }
})
