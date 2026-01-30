import { defineStore } from 'pinia'
import api from '../services/api'

export const useBatchStore = defineStore('batches', {
  state: () => ({
    batches: [],
    activeBatch: null,  // For backwards compatibility
    activeBatches: [],  // New: support multiple active batches
    loading: false,
    error: null
  }),

  actions: {
    async fetchBatches() {
      this.loading = true
      try {
        const response = await api.getBatches()
        this.batches = response.data
      } catch (error) {
        this.error = error.message
      } finally {
        this.loading = false
      }
    },

    async fetchActiveBatch() {
      try {
        const response = await api.getActiveBatch()
        this.activeBatch = response.data
        return response.data
      } catch (error) {
        this.activeBatch = null
        return null
      }
    },

    async fetchActiveBatches() {
      try {
        // Fetch all batches and filter active ones
        const response = await api.getBatches()
        this.activeBatches = response.data.filter(b => b.status === 'active')
        return this.activeBatches
      } catch (error) {
        this.activeBatches = []
        return []
      }
    },

    async createBatch(batchData) {
      try {
        const response = await api.createBatch(batchData)
        this.batches.push(response.data)
        this.activeBatch = response.data
        // Refresh active batches list
        await this.fetchActiveBatches()
        return response.data
      } catch (error) {
        this.error = error.message
        throw error
      }
    },

    async closeBatch(id) {
      try {
        const response = await api.closeBatch(id)
        const index = this.batches.findIndex(b => b.id === id)
        if (index !== -1) {
          this.batches[index].status = 'closed'
        }
        // Refresh active batches list
        await this.fetchActiveBatches()
        // Also clear activeBatch if it was the one closed
        if (this.activeBatch && this.activeBatch.id === id) {
          this.activeBatch = null
        }
        return response.data
      } catch (error) {
        this.error = error.message
        throw error
      }
    }
  }
})
