import { defineStore } from 'pinia'
import api from '../services/api'

export const useOtherExpensesStore = defineStore('otherExpenses', {
  state: () => ({
    expenses: [],
    summary: null,
    loading: false,
    error: null
  }),

  actions: {
    async fetchOtherExpenses(startDate = null, endDate = null) {
      this.loading = true
      this.error = null
      try {
        const params = {}
        if (startDate) params.start_date = startDate
        if (endDate) params.end_date = endDate
        
        const response = await api.getOtherExpenses(params)
        this.expenses = response.data
      } catch (error) {
        console.error('Error fetching other expenses:', error)
        this.error = error.message
      } finally {
        this.loading = false
      }
    },

    async fetchOtherExpensesSummary(startDate = null, endDate = null) {
      try {
        const params = {}
        if (startDate) params.start_date = startDate
        if (endDate) params.end_date = endDate
        
        const response = await api.getOtherExpensesSummary(params)
        this.summary = response.data
      } catch (error) {
        console.error('Error fetching other expenses summary:', error)
      }
    },

    async createOtherExpense(expenseData) {
      this.loading = true
      this.error = null
      try {
        const response = await api.createOtherExpense(expenseData)
        this.expenses.unshift(response.data)
        return response.data
      } catch (error) {
        console.error('Error creating other expense:', error)
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async updateOtherExpense(id, expenseData) {
      this.loading = true
      this.error = null
      try {
        const response = await api.updateOtherExpense(id, expenseData)
        const index = this.expenses.findIndex(e => e.id === id)
        if (index !== -1) {
          this.expenses[index] = response.data
        }
        return response.data
      } catch (error) {
        console.error('Error updating other expense:', error)
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async deleteOtherExpense(id) {
      this.loading = true
      this.error = null
      try {
        await api.deleteOtherExpense(id)
        this.expenses = this.expenses.filter(e => e.id !== id)
      } catch (error) {
        console.error('Error deleting other expense:', error)
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    }
  }
})
