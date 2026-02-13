<template>
  <div class="p-6">
    <h2 class="text-3xl font-bold mb-6">📈 Аналитика производства</h2>
    
    <!-- Финансовая сводка -->
    <div v-if="financialSummary" class="mb-6">
      <h3 class="text-xl font-bold mb-4">💰 Финансовые показатели за период</h3>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
        <div class="bg-gradient-blue rounded-xl shadow-lg p-6 text-white">
          <h4 class="text-sm mb-1" style="opacity: 0.9;">Выручка</h4>
          <p class="text-3xl font-bold">{{ financialSummary.total_revenue.toLocaleString() }} ₸</p>
        </div>
        <div class="bg-gradient-orange rounded-xl shadow-lg p-6 text-white">
          <h4 class="text-sm mb-1" style="opacity: 0.9;">Себестоимость</h4>
          <p class="text-3xl font-bold">{{ financialSummary.total_cost.toLocaleString() }} ₸</p>
        </div>
        <div class="bg-gradient-green rounded-xl shadow-lg p-6 text-white">
          <h4 class="text-sm mb-1" style="opacity: 0.9;">Прибыль</h4>
          <p class="text-3xl font-bold">{{ financialSummary.total_profit.toLocaleString() }} ₸</p>
        </div>
        <div class="bg-gradient-purple rounded-xl shadow-lg p-6 text-white">
          <h4 class="text-sm mb-1" style="opacity: 0.9;">Рентабельность</h4>
          <p class="text-3xl font-bold">{{ financialSummary.avg_profitability.toFixed(2) }}%</p>
        </div>
      </div>
      
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div class="card">
          <h4 class="text-sm text-slate-600 mb-1">Произведено</h4>
          <p class="text-2xl font-bold text-green-600">{{ financialSummary.total_output_kg.toLocaleString() }} кг</p>
        </div>
        <div class="card">
          <h4 class="text-sm text-slate-600 mb-1">Было сырья</h4>
          <p class="text-2xl font-bold text-blue-600">{{ financialSummary.total_input_kg.toLocaleString() }} кг</p>
        </div>
        <div class="card">
          <h4 class="text-sm text-slate-600 mb-1">Потери</h4>
          <p class="text-2xl font-bold text-orange-600">{{ financialSummary.total_loss_kg.toLocaleString() }} кг ({{ financialSummary.loss_percent.toFixed(2) }}%)</p>
        </div>
      </div>
    </div>
    
    <!-- Фильтр по датам -->
    <div class="card mb-6">
      <h3 class="font-bold mb-3">Фильтр</h3>
      <div class="flex gap-4 items-end">
        <div class="flex-1">
          <label>Начальная дата</label>
          <input type="date" v-model="startDate" class="w-full">
        </div>
        <div class="flex-1">
          <label>Конечная дата</label>
          <input type="date" v-model="endDate" class="w-full">
        </div>
        <button @click="loadAnalytics(); loadFinancialSummary()" class="btn-primary">
          Применить фильтр
        </button>
        <button @click="resetFilter" class="btn-secondary">
          Сбросить
        </button>
      </div>
    </div>
    
    <!-- История отчётов -->
    <div v-if="reports.length > 0" class="space-y-4">
      <div v-for="report in reports" :key="report.date" class="card">
        <div class="mb-4">
          <h3 class="text-xl font-bold text-blue-600">{{ formatDate(report.date) }}</h3>
          <p class="text-sm text-slate-600">Всего произведено: <span class="font-bold">{{ report.total_output_kg.toLocaleString() }} кг</span></p>
        </div>
        
        <!-- Этапы -->
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-4">
          <!-- Этап 1 -->
          <div v-if="report.stage_1_products && report.stage_1_products.length > 0" 
               class="p-4 rounded-lg" style="background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);">
            <h4 class="font-bold mb-2 text-blue-700">📦 Этап 1</h4>
            <p class="text-sm mb-2">Всего: {{ calculateStageTotal(report.stage_1_products).toLocaleString() }} кг</p>
            <div class="space-y-2">
              <div v-for="(product, idx) in report.stage_1_products" :key="'s1-' + idx" class="text-sm">
                <div class="flex justify-between">
                  <span :class="product.product_name.includes('Потери') ? 'text-orange-500 font-semibold' : ''">
                    {{ product.product_name.includes('Потери') ? 'ℹ️ ' : '' }}{{ product.product_name }}
                  </span>
                  <span class="font-bold" :class="product.product_name.includes('Потери') ? 'text-orange-500' : ''">
                    {{ product.kg.toLocaleString() }} кг ({{ product.percent.toFixed(1) }}%)
                  </span>
                </div>
              </div>
            </div>
          </div>
          
          <!-- Этап 2 -->
          <div v-if="report.stage_2_products && report.stage_2_products.length > 0" 
               class="p-4 rounded-lg" style="background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);">
            <h4 class="font-bold mb-2 text-green-700">⚙️ Этап 2</h4>
            <p class="text-sm mb-2">Всего: {{ calculateStageTotal(report.stage_2_products).toLocaleString() }} кг</p>
            <div class="space-y-2">
              <div v-for="(product, idx) in report.stage_2_products" :key="'s2-' + idx" class="text-sm">
                <div class="flex justify-between">
                  <span :class="product.product_name.includes('Потери') ? 'text-orange-500 font-semibold' : ''">
                    {{ product.product_name.includes('Потери') ? 'ℹ️ ' : '' }}{{ product.product_name }}
                  </span>
                  <span class="font-bold" :class="product.product_name.includes('Потери') ? 'text-orange-500' : ''">
                    {{ product.kg.toLocaleString() }} кг ({{ product.percent.toFixed(1) }}%)
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div v-else class="card text-center p-8">
      <p class="text-slate-500">Нет данных за выбранный период</p>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import api from '../services/api'

export default {
  name: 'AnalyticsView',
  setup() {
    const reports = ref([])
    const financialSummary = ref(null)
    const startDate = ref('')
    const endDate = ref('')
    
    const loadAnalytics = async () => {
      try {
        const params = {}
        if (startDate.value) params.start_date = startDate.value
        if (endDate.value) params.end_date = endDate.value
        
        const response = await api.getAnalytics(params)
        reports.value = response.data
      } catch (error) {
        console.error('Ошибка загрузки аналитики:', error)
        alert('Не удалось загрузить аналитику')
      }
    }
    
    const loadFinancialSummary = async () => {
      try {
        const params = {}
        if (startDate.value) params.start_date = startDate.value
        if (endDate.value) params.end_date = endDate.value
        
        const response = await api.getFinancialSummary(params)
        financialSummary.value = response.data
      } catch (error) {
        console.error('Ошибка загрузки финансовой сводки:', error)
      }
    }
    
    const resetFilter = () => {
      startDate.value = ''
      endDate.value = ''
      loadAnalytics()
      loadFinancialSummary()
    }
    
    const formatDate = (dateString) => {
      const date = new Date(dateString)
      return date.toLocaleDateString('ru-RU', { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric',
        weekday: 'long'
      })
    }
    
    const calculateStageTotal = (products) => {
      return products.reduce((sum, p) => sum + p.kg, 0)
    }
    
    onMounted(() => {
      loadAnalytics()
      loadFinancialSummary()
    })
    
    return {
      reports,
      financialSummary,
      startDate,
      endDate,
      loadAnalytics,
      loadFinancialSummary,
      resetFilter,
      formatDate,
      calculateStageTotal
    }
  }
}
</script>
