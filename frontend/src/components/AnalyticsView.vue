<template>
  <div class="p-6">
    <h2 class="text-3xl font-bold mb-6">📈 Аналитика производства</h2>
    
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
        <button @click="loadAnalytics" class="btn-primary">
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
                  <span>{{ product.product_name }}</span>
                  <span class="font-bold">{{ product.kg.toLocaleString() }} кг ({{ product.percent.toFixed(1) }}%)</span>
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
                  <span>{{ product.product_name }}</span>
                  <span class="font-bold">{{ product.kg.toLocaleString() }} кг ({{ product.percent.toFixed(1) }}%)</span>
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
    
    const resetFilter = () => {
      startDate.value = ''
      endDate.value = ''
      loadAnalytics()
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
    })
    
    return {
      reports,
      startDate,
      endDate,
      loadAnalytics,
      resetFilter,
      formatDate,
      calculateStageTotal
    }
  }
}
</script>
