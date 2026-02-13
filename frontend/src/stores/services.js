import { defineStore } from 'pinia'
import api from '../services/api'

export const useServicesStore = defineStore('services', {
  state: () => ({
    services: [],
    summary: null,
    loading: false,
    error: null
  }),

  actions: {
    async fetchServices(startDate = null, endDate = null) {
      this.loading = true
      this.error = null
      try {
        const params = {}
        if (startDate) params.start_date = startDate
        if (endDate) params.end_date = endDate
        
        const response = await api.getServices(params)
        this.services = response.data
      } catch (error) {
        console.error('Error fetching services:', error)
        this.error = error.message
      } finally {
        this.loading = false
      }
    },

    async fetchServicesSummary(startDate = null, endDate = null) {
      try {
        const params = {}
        if (startDate) params.start_date = startDate
        if (endDate) params.end_date = endDate
        
        const response = await api.getServicesSummary(params)
        this.summary = response.data
      } catch (error) {
        console.error('Error fetching services summary:', error)
      }
    },

    async createService(serviceData) {
      this.loading = true
      this.error = null
      try {
        const response = await api.createService(serviceData)
        this.services.unshift(response.data)
        return response.data
      } catch (error) {
        console.error('Error creating service:', error)
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async updateService(id, serviceData) {
      this.loading = true
      this.error = null
      try {
        const response = await api.updateService(id, serviceData)
        const index = this.services.findIndex(s => s.id === id)
        if (index !== -1) {
          this.services[index] = response.data
        }
        return response.data
      } catch (error) {
        console.error('Error updating service:', error)
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async deleteService(id) {
      this.loading = true
      this.error = null
      try {
        await api.deleteService(id)
        this.services = this.services.filter(s => s.id !== id)
      } catch (error) {
        console.error('Error deleting service:', error)
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    }
  }
})
