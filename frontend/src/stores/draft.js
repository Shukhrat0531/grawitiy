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
    ],
    // Прогнозные проценты для каждого продукта
    forecast: null  // { products: [{ name, percent, bags, remainder }], lossPercent }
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
        const percent = (kg / state.testKg) * 100  // Считаем от исходного сырья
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
    },
    
    // Инициализировать прогноз из текущих значений
    initializeForecast() {
      const products = []
      for (const p of this.products) {
        const kg = (p.bags * p.bagWeight) + p.remainder
        const percent = this.testKg > 0 ? (kg / this.testKg * 100) : 0
        products.push({
          name: p.name,
          percent: percent,
          constantPrice: p.constantPrice,
          bagWeight: p.bagWeight,
          bags: p.bags,
          remainder: p.remainder
        })
      }
      
      const totalProduced = products.reduce((sum, p) => sum + (p.bags * p.bagWeight + p.remainder), 0)
      const lossPercent = this.testKg > 0 ? ((this.testKg - totalProduced) / this.testKg * 100) : 0
      
      this.forecast = { products, lossPercent }
    },
    
    // Обновить процент продукта в прогнозе с автоматическим пересчетом других
    updateForecastPercent(index, newPercent) {
      if (!this.forecast) return
      
      const oldPercent = this.forecast.products[index].percent
      const delta = newPercent - oldPercent
      
      // Обновляем целевой продукт
      this.forecast.products[index].percent = newPercent
      
      if (delta === 0) return
      
      // Находим продукты для корректировки (не константные и не текущий)
      const adjustableProducts = this.forecast.products
        .map((p, i) => ({ ...p, index: i }))
        .filter((p, i) => i !== index && !p.constantPrice)
      
      if (adjustableProducts.length === 0) {
        // Если нет продуктов для корректировки, прос то обновляем потери
        const totalPercent = this.forecast.products.reduce((sum, p) => sum + p.percent, 0)
        this.forecast.lossPercent = Math.max(0, 100 - totalPercent)
        return
      }
      
      // Рассчитываем общую сумму процентов корректируемых продуктов
      const totalAdjustable = adjustableProducts.reduce((sum, p) => sum + p.percent, 0)
      
      if (totalAdjustable <= 0) {
        const totalPercent = this.forecast.products.reduce((sum, p) => sum + p.percent, 0)
        this.forecast.lossPercent = Math.max(0, 100 - totalPercent)
        return
      }
      
      // Пропорционально распределяем delta
      for (const product of adjustableProducts) {
        const proportion = product.percent / totalAdjustable
        const adjustment = delta * proportion
        this.forecast.products[product.index].percent = Math.max(0, product.percent - adjustment)
      }
      
      // Пересчитываем потери
      const totalPercent = this.forecast.products.reduce((sum, p) => sum + p.percent, 0)
      this.forecast.lossPercent = Math.max(0, 100 - totalPercent)
      
      // Обновляем мешки и остатки для всех продуктов
      this.updateForecastQuantities()
    },
    
    // Обновить мешки и остатки по процентам
    updateForecastQuantities() {
      if (!this.forecast) return
      
      for (const product of this.forecast.products) {
        const targetKg = this.testKg * (product.percent / 100)
        const bags = Math.floor(targetKg / product.bagWeight)
        const remainder = targetKg - (bags * product.bagWeight)
        
        product.bags = bags
        product.remainder = Math.round(remainder * 10) / 10  // округляем до 0.1
      }
    },
    
    // Сбросить прогноз
    resetForecast() {
      this.forecast = null
    },
    
    // Применить прогноз к фактическим значениям
    applyForecast() {
      if (!this.forecast) return
      
      for (let i = 0; i < this.products.length; i++) {
        const forecastProduct = this.forecast.products[i]
        this.products[i].bags = forecastProduct.bags
        this.products[i].remainder = forecastProduct.remainder
      }
      
      // Не сбрасываем прогноз, чтобы можно было продолжить корректировку
    }
  }
})
