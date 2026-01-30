import { defineStore } from 'pinia'

export const useDraftStore = defineStore('draft', {
  state: () => ({
    testKg: 1000,
    purchasePrice: 155,
    serviceCost: 13,
    targetProfitability: 35,
    products: [
      { name: 'Курпа 2 размера', bags: 0, remainder: 0, bagWeight: 50, salePrice: 260, constantPrice: false },
      { name: 'Ем (корм)', bags: 0, remainder: 0, bagWeight: 40, salePrice: 110, constantPrice: true },
      { name: 'Сечка', bags: 0, remainder: 0, bagWeight: 50, salePrice: 80, constantPrice: false },
      { name: 'Сечка мука', bags: 0, remainder: 0, bagWeight: 40, salePrice: 300, constantPrice: false }
    ]
  }),

  getters: {
    calculations(state) {
      const costPerKg = state.purchasePrice + state.serviceCost
      
      let totalProduced = 0
      for (const p of state.products) {
        totalProduced += (p.bags * p.bagWeight) + p.remainder
      }
      
      if (totalProduced === 0) {
        return {
          totalProduced: 0,
          totalCost: 0,
          totalRevenue: 0,
          grossMargin: 0,
          currentProfitability: 0,
          products: []
        }
      }
      
      const totalCost = totalProduced * costPerKg
      const products = []
      let totalRevenue = 0
      
      for (const p of state.products) {
        const kg = (p.bags * p.bagWeight) + p.remainder
        const percent = (kg / totalProduced) * 100
        const revenue = kg * p.salePrice
        const cost = kg * costPerKg
        const margin = revenue - cost
        
        totalRevenue += revenue
        
        products.push({
          ...p,
          kg,
          percent,
          revenue,
          cost,
          margin
        })
      }
      
      const grossMargin = totalRevenue - totalCost
      const currentProfitability = totalCost > 0 ? (grossMargin / totalCost) * 100 : 0
      
      // Расчёт целевой прибыли
      const targetMargin = totalCost * (state.targetProfitability / 100)
      const neededRevenue = totalCost + targetMargin
      
      // Вычисляем сколько выручки уже есть от константных продуктов
      let constantRevenue = 0
      let nonConstantKg = 0
      let nonConstantCurrentRevenue = 0
      let nonConstantCount = 0
      
      for (const product of products) {
        if (product.constantPrice) {
          constantRevenue += product.revenue
        } else {
          nonConstantKg += product.kg
          nonConstantCurrentRevenue += product.revenue
          if (product.kg > 0) {
            nonConstantCount++
          }
        }
      }
      
      // Сколько выручки нужно от неконстантных продуктов
      const remainingRevenue = neededRevenue - constantRevenue
      
      // Сколько дополнительной выручки нужно добавить
      const additionalRevenueNeeded = remainingRevenue - nonConstantCurrentRevenue
      
      // Надбавка на кг для всех неконстантных продуктов (делим на количество продуктов)
      const totalPriceIncrease = nonConstantKg > 0 ? additionalRevenueNeeded / nonConstantKg : 0
      const priceIncreasePerProduct = nonConstantCount > 0 ? Math.round(totalPriceIncrease / nonConstantCount) : 0
      
      for (const product of products) {
        if (product.constantPrice) {
          product.newPrice = product.salePrice
          product.priceIncrease = 0
        } else if (product.kg > 0) {
          product.priceIncrease = priceIncreasePerProduct
          product.newPrice = product.salePrice + priceIncreasePerProduct
        } else {
          product.newPrice = product.salePrice
          product.priceIncrease = 0
        }
      }
      
      return {
        totalProduced,
        totalCost,
        totalRevenue,
        grossMargin,
        currentProfitability,
        targetMargin,
        neededRevenue,
        priceIncreasePerProduct,
        nonConstantCount,
        products
      }
    }
  },

  actions: {
    updateField(field, value) {
      this[field] = parseInt(value) || 0
    },

    updateProduct(index, field, value) {
      this.products[index][field] = value
    }
  }
})
