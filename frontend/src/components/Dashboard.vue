<template>
  <div class="p-6">
    <h2 class="text-3xl font-bold mb-2">📊 Дашборд</h2>
    <p class="text-slate-600 mb-6">Обзор производства</p>

    <div class="card mb-6">
      <label class="text-sm font-medium mb-2">Выберите дату</label>
      <input type="date" v-model="selectedDate" @change="loadReport" class="mb-4">
      
      <button @click="loadReport" class="btn-primary">🔄 Обновить данные</button>
    </div>

    <div v-if="loading" class="card text-center" style="padding: 3rem;">
      <p class="text-slate-500 text-lg">⏳ Загрузка...</p>
    </div>

    <div v-else-if="error" class="card text-center" style="padding: 3rem;">
      <p class="text-red-600 text-lg">❌ {{ error }}</p>
      <p class="text-sm text-slate-400 mt-2">Попробуйте выбрать другую дату или создайте отчёт в разделе "Производство"</p>
    </div>

    <div v-else-if="report">
      <!-- Сводка общая -->
      <div class="card mb-6">
        <h3 class="text-xl font-bold mb-4 text-slate-900">📅 Отчёт за {{ formatDate(selectedDate) }}</h3>
        <div class="p-6 bg-slate-50 rounded-lg border-2 border-blue-200">
          <p class="text-sm text-slate-600 mb-2">Всего произведено</p>
          <p class="text-5xl font-bold text-slate-900">{{ report.total_output_kg.toLocaleString() }}</p>
          <p class="text-xl mt-1 text-slate-700">кг</p>
        </div>
      </div>

      <!-- Разбивка по этапам -->
      <div v-if="report.stage_1_products && report.stage_1_products.length > 0" class="card mb-6">
        <h3 class="text-xl font-bold mb-4 text-slate-900">📦 Этап 1: Первичная обработка</h3>
        <div class="space-y-4">
          <div v-for="(product, index) in report.stage_1_products" :key="'stage1-' + index" 
               class="p-4 rounded-lg border-2 border-blue-200 hover:border-blue-400 transition-colors bg-blue-50">
            <div class="mb-3">
              <div class="flex justify-between mb-1">
                <span :class="product.product_name.includes('Потери') ? 'text-orange-500 text-sm' : ''">
                  {{ product.product_name.includes('Потери') ? 'ℹ️ ' : '' }}{{ product.product_name }}
                </span>
                <span class="font-bold" :class="product.product_name.includes('Потери') ? 'text-orange-500' : ''">
                  {{ product.kg.toLocaleString() }} кг ({{ product.percent.toFixed(1) }}%)
                </span>
              </div>
              <div class="w-full bg-slate-200 rounded-full h-2">
                <div 
                  class="h-2 rounded-full" 
                  :style="{ 
                    width: product.percent + '%',
                    background: product.product_name.includes('Потери') 
                      ? 'linear-gradient(90deg, #fb923c 0%, #f97316 100%)' 
                      : 'linear-gradient(90deg, #3b82f6 0%, #2563eb 100%)'
                  }"
                ></div>
              </div>
            </div>
            
            <div class="flex justify-between text-sm text-slate-600">
              <span>{{ product.kg.toLocaleString() }} кг</span>
              <span>Этап 1</span>
            </div>
          </div>
        </div>
      </div>

      <div v-if="report.stage_2_products && report.stage_2_products.length > 0" class="card mb-6">
        <h3 class="text-xl font-bold mb-4 text-slate-900">⚙️ Этап 2: Вторичная обработка</h3>
        <div class="space-y-4">
          <div v-for="(product, index) in report.stage_2_products" :key="'stage2-' + index" 
               class="p-4 rounded-lg border-2 border-green-200 hover:border-green-400 transition-colors bg-green-50">
            <div class="flex justify-between items-center mb-2">
              <span class="font-bold text-lg">{{ product.product_name }}</span>
              <span class="text-2xl font-bold text-green-600">{{ product.percent.toFixed(1) }}%</span>
            </div>
            
            <!-- Progress bar -->
            <div class="w-full bg-green-200 rounded-full h-3 mb-2">
              <div class="h-3 rounded-full transition-all duration-500" 
                   style="background: linear-gradient(90deg, #10b981 0%, #059669 100%);"
                   :style="{ width: product.percent + '%' }"></div>
            </div>
            
            <div class="flex justify-between text-sm text-slate-600">
              <span>{{ product.kg.toLocaleString() }} кг</span>
              <span>Этап 2</span>
            </div>
          </div>
        </div>
      </div>

      <div v-if="(!report.stage_1_products || report.stage_1_products.length === 0) && 
                 (!report.stage_2_products || report.stage_2_products.length === 0)" 
           class="card text-center" style="padding: 3rem;">
        <p class="text-slate-500">Нет данных о продукции за выбранную дату</p>
      </div>
    </div>

    <div v-else class="card text-center" style="padding: 4rem;">
      <div style="font-size: 4rem; margin-bottom: 1rem;">🌾</div>
      <h3 class="text-2xl font-bold mb-4">Добро пожаловать в MillERP!</h3>
      <p class="text-slate-600 mb-6">Выберите дату выше, чтобы увидеть отчёт о производстве</p>
      <p class="text-sm text-slate-400">Или создайте новый отчёт в разделе "Производство"</p>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useProductionStore } from '../stores/production'

export default {
  name: 'Dashboard',
  setup() {
    const productionStore = useProductionStore()
    
    const selectedDate = ref(new Date().toISOString().split('T')[0])
    const report = ref(null)
    const loading = ref(false)
    const error = ref(null)
    
    const formatDate = (dateStr) => {
      const date = new Date(dateStr)
      return date.toLocaleDateString('ru-RU', { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
      })
    }
    
    const loadReport = async () => {
      loading.value = true
      error.value = null
      report.value = null
      
      try {
        const data = await productionStore.getDailyReport(selectedDate.value)
        report.value = data
      } catch (err) {
        console.error('Error loading report:', err)
        error.value = 'Не удалось загрузить отчёт за эту дату'
      } finally {
        loading.value = false
      }
    }
    
    onMounted(() => {
      loadReport()
    })
    
    return {
      selectedDate,
      report,
      loading,
      error,
      formatDate,
      loadReport
    }
  }
}
</script>
