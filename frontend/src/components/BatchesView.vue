<template>
  <div class="p-6">
    <h2 class="text-3xl font-bold mb-2">🌾 Партии сырья</h2>
    <p class="text-slate-600 mb-6">Управление партиями курпы</p>

    <!-- Create batch form -->
    <div class="card mb-6">
      <h3 class="text-xl font-bold mb-4">Создать новую партию</h3>
      
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div>
          <label>Продукт (сырьё)</label>
          <select v-model="form.product_id">
            <option value="">Выберите продукт</option>
            <option v-for="p in products" :key="p.id" :value="p.id">
              {{ p.name }}
            </option>
          </select>
        </div>
        <div>
          <label>Количество (кг)</label>
          <input type="number" v-model="form.quantity_kg" placeholder="62000">
        </div>
        <div>
          <label>Цена закупа (₸/кг)</label>
          <input type="number" v-model="form.purchase_price_per_kg" placeholder="150">
        </div>
      </div>
      <div class="mt-4">
        <button class="btn-primary" @click="createBatch">
          Создать партию
        </button>
      </div>
    </div>

    <!-- Active batches -->
    <div v-if="activeBatches.length > 0" class="mb-6">
      <h3 class="text-xl font-bold mb-4">🔥 Активные партии</h3>
      <div v-for="batch in activeBatches" :key="batch.id" class="card mb-4">
        <div class="flex justify-between items-center gap-4 mb-3">
          <div class="flex-1">
            <h4 class="font-bold text-lg">Партия #{{ batch.id }}</h4>
            <p class="text-sm text-slate-600 mb-2">{{ getProductName(batch.product_id) }}</p>
            
            <!-- Остаток партии -->
            <div class="mb-2">
              <div class="flex justify-between text-sm mb-1">
                <span class="font-medium">Остаток:</span>
                <span class="font-bold text-blue-600">{{ batch.remaining_kg.toLocaleString() }} кг / {{ batch.quantity_kg.toLocaleString() }} кг</span>
              </div>
              
              <!-- Прогресс-бар использования -->
              <div class="w-full bg-slate-200 rounded-full h-2">
                <div 
                  class="h-2 rounded-full transition-all duration-300" 
                  :style="{ 
                    width: ((batch.quantity_kg - batch.remaining_kg) / batch.quantity_kg * 100) + '%',
                    background: batch.remaining_kg < batch.quantity_kg * 0.2 ? 'linear-gradient(90deg, #ef4444 0%, #dc2626 100%)' : 'linear-gradient(90deg, #3b82f6 0%, #2563eb 100%)'
                  }"
                ></div>
              </div>
              <p class="text-xs text-slate-500 mt-1">
                Использовано: {{ ((batch.quantity_kg - batch.remaining_kg) / batch.quantity_kg * 100).toFixed(1) }}%
              </p>
            </div>
            
            <p class="text-sm text-slate-600">Цена закупа: {{ batch.purchase_price_per_kg }} ₸/кг</p>
            <p class="text-xs text-slate-400">Создана: {{ new Date(batch.created_at).toLocaleDateString('ru-RU') }}</p>
          </div>
          <button @click="closeBatch(batch.id)" class="btn-primary" style="width: 140px; height: 50px; padding: 0.5rem 1rem; font-size: 0.875rem;">
            ✅ Закрыть
          </button>
        </div>
      </div>
    </div>

    <!-- Batch statistics modal -->
    <div v-if="statisticsData" class="card mb-6">
      <h3 class="text-xl font-bold mb-4">📊 Результаты партии</h3>
      
      <!-- Production metrics -->
      <h4 class="font-bold mb-3 mt-6">📦 Производство</h4>
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-4">
        <div class="bg-gradient-blue rounded-xl shadow-lg p-6 text-white">
          <h3 class="text-sm mb-1" style="opacity: 0.9;">Было сырья</h3>
          <p class="text-3xl font-bold">{{ statisticsData.initial_quantity_kg.toLocaleString() }} кг</p>
        </div>
        <div class="bg-gradient-green rounded-xl shadow-lg p-6 text-white">
          <h3 class="text-sm mb-1" style="opacity: 0.9;">Произведено</h3>
          <p class="text-3xl font-bold">{{ statisticsData.total_produced_kg.toLocaleString() }} кг</p>
        </div>
        <div class="bg-gradient-orange rounded-xl shadow-lg p-6 text-white">
          <h3 class="text-sm mb-1" style="opacity: 0.9;">Потери</h3>
          <p class="text-3xl font-bold">{{ statisticsData.loss_kg.toLocaleString() }} кг</p>
          <p class="text-sm" style="opacity: 0.75;">{{ statisticsData.loss_percent.toFixed(2) }}%</p>
        </div>
      </div>
      
      <!-- Financial metrics -->
      <h4 class="font-bold mb-3 mt-6">💰 Финансовые показатели</h4>
      <div class="grid grid-cols-1 sm:grid-cols-4 gap-4 mb-4">
        <div class="rounded-xl shadow-lg p-6 text-white" style="background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);">
          <h3 class="text-sm mb-1" style="opacity: 0.9;">Выручка</h3>
          <p class="text-2xl font-bold">{{ (statisticsData.total_revenue || 0).toLocaleString() }} ₸</p>
        </div>
        <div class="rounded-xl shadow-lg p-6 text-white" style="background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);">
          <h3 class="text-sm mb-1" style="opacity: 0.9;">Себестоимость</h3>
          <p class="text-2xl font-bold">{{ (statisticsData.total_cost || 0).toLocaleString() }} ₸</p>
        </div>
        <div class="rounded-xl shadow-lg p-6 text-white" :style="{ background: (statisticsData.profit || 0) >= 0 ? 'linear-gradient(135deg, #10b981 0%, #059669 100%)' : 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)' }">
          <h3 class="text-sm mb-1" style="opacity: 0.9;">Прибыль</h3>
          <p class="text-2xl font-bold">{{ (statisticsData.profit || 0).toLocaleString() }} ₸</p>
        </div>
        <div class="rounded-xl shadow-lg p-6 text-white" :style="{ background: (statisticsData.profitability_percent || 0) >= 0 ? 'linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%)' : 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)' }">
          <h3 class="text-sm mb-1" style="opacity: 0.9;">Рентабельность</h3>
          <p class="text-2xl font-bold">{{ (statisticsData.profitability_percent || 0).toFixed(2) }}%</p>
        </div>
      </div>
      
      <!-- Profit per kg - NEW -->
      <div class="card mb-4" style="background: linear-gradient(135deg, #ec4899 0%, #be185d 100%); color: white;">
        <h3 class="text-sm mb-1" style="opacity: 0.9;">💎 Прибыль с 1 кг сырья</h3>
        <p class="text-4xl font-bold">{{ (statisticsData.profit_per_kg || 0).toLocaleString() }} ₸/кг</p>
        <p class="text-sm mt-2" style="opacity: 0.85;">
          {{ (statisticsData.profit_per_kg || 0) >= 0 ? 'Заработано' : 'Убыток' }} с каждого килограмма
        </p>
      </div>
      
      <h4 class="font-bold mb-3 mt-6">📊 Структура производства</h4>
      <div class="space-y-3">
        <div v-for="product in statisticsData.products_breakdown" :key="product.product_name" class="mb-3">
          <div class="flex justify-between mb-1">
            <span :class="product.product_name === 'Потери' ? 'text-orange-600 font-semibold' : ''">
              {{ product.product_name === 'Потери' ? '⚠️ ' : '' }}{{ product.product_name }}
            </span>
            <span class="font-bold" :class="product.product_name === 'Потери' ? 'text-orange-600' : ''">
              {{ product.total_kg.toLocaleString() }} кг ({{ product.percent.toFixed(1) }}%)
            </span>
          </div>
          <div class="w-full bg-slate-200 rounded-full h-2">
            <div 
              class="h-2 rounded-full" 
              :style="{ 
                width: product.percent + '%',
                background: product.product_name === 'Потери' 
                  ? 'linear-gradient(90deg, #f97316 0%, #ea580c 100%)' 
                  : 'linear-gradient(90deg, #3b82f6 0%, #2563eb 100%)'
              }"
            ></div>
          </div>
        </div>
      </div>
      
      <button class="btn-secondary mt-4" @click="closeStatistics">Закрыть</button>
    </div>

    <!-- Batches history -->
    <div class="card">
      <h3 class="text-xl font-bold mb-4">История партий</h3>
      
      <table v-if="batches.length > 0">
        <thead>
          <tr>
            <th>ID</th>
            <th>Количество (кг)</th>
            <th>Цена (₸/кг)</th>
            <th>Статус</th>
            <th>Дата создания</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="batch in batches" :key="batch.id" 
              @click="viewBatchDetails(batch)" 
              style="cursor: pointer;"
              class="hover-row">
            <td>{{ batch.id }}</td>
            <td>{{ batch.quantity_kg.toLocaleString() }}</td>
            <td>{{ batch.purchase_price_per_kg }}</td>
            <td>
              <span v-if="batch.status === 'active'" class="text-green-600">● Активная</span>
              <span v-else class="text-slate-600">● Закрыта</span>
            </td>
            <td>{{ new Date(batch.created_at).toLocaleDateString() }}</td>
          </tr>
        </tbody>
      </table>
      
      <div v-else class="text-center p-4 text-slate-500">
        Нет партий
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useBatchStore } from '../stores/batches'
import { useProductStore } from '../stores/products'
import { storeToRefs } from 'pinia'
import api from '../services/api'

export default {
  name: 'BatchesView',
  setup() {
    const batchStore = useBatchStore()
    const productStore = useProductStore()
    const { batches, activeBatches } = storeToRefs(batchStore)
    const { products } = storeToRefs(productStore)
    
    const form = ref({
      product_id: '',
      quantity_kg: '',
      purchase_price_per_kg: ''
    })
    
    const statisticsData = ref(null)
    const isClosing = ref(false)
    
    const createBatch = async () => {
      try {
        // Validate form
        if (!form.value.product_id) {
          alert('Пожалуйста, выберите продукт')
          return
        }
        if (!form.value.quantity_kg || form.value.quantity_kg <= 0) {
          alert('Пожалуйста, укажите количество (больше 0)')
          return
        }
        if (!form.value.purchase_price_per_kg || form.value.purchase_price_per_kg <= 0) {
          alert('Пожалуйста, укажите цену закупа (больше 0)')
          return
        }

        await batchStore.createBatch({
          product_id: parseInt(form.value.product_id),
          quantity_kg: parseFloat(form.value.quantity_kg),
          purchase_price_per_kg: parseFloat(form.value.purchase_price_per_kg)
        })
        form.value = { product_id: '', quantity_kg: '', purchase_price_per_kg: '' }
        alert('✅ Партия успешно создана!')
      } catch (err) {
        console.error('Error creating batch:', err)
        const errorMessage = err.response?.data?.detail || err.message || 'Неизвестная ошибка'
        alert('❌ Ошибка при создании партии: ' + errorMessage)
      }
    }
    
    const closeBatch = async (batchId) => {
      // Защита от повторных вызовов
      if (isClosing.value) {
        console.log('Already closing, ignoring duplicate call')
        return
      }
      
      if (!confirm('Вы уверены, что хотите закрыть партию? Это действие необратимо.')) {
        return
      }
      
      try {
        isClosing.value = true
        console.log('=== STARTING BATCH CLOSE ===')
        console.log('Closing batch, ID:', batchId)
        const stats = await batchStore.closeBatch(batchId)
        console.log('Received stats from API:', stats)
        statisticsData.value = stats
        console.log('statisticsData.value set to:', statisticsData.value)
        console.log('=== BATCH CLOSE COMPLETE, STATISTICS SHOULD BE VISIBLE ===')
      } catch (err) {
        console.error('=== ERROR CLOSING BATCH ===', err)
      } finally {
        isClosing.value = false
      }
    }
    
    const closeStatistics = async () => {
      statisticsData.value = null
      await batchStore.fetchBatches()
      await batchStore.fetchActiveBatches()
    }
    
    const viewBatchDetails = async (batch) => {
      try {
        console.log('Loading statistics for batch:', batch.id)
        const response = await api.getBatchStatistics(batch.id)
        statisticsData.value = response.data
        console.log('Loaded statistics:', response.data)
      } catch (err) {
        console.error('Error loading batch statistics:', err)
        alert('Не удалось загрузить статистику партии')
      }
    }
    
    onMounted(async () => {
      await batchStore.fetchBatches()
      await batchStore.fetchActiveBatches()
      await productStore.fetchProducts()
    })
    
    const getProductName = (productId) => {
      const product = products.value.find(p => p.id === productId)
      return product ? product.name : `Продукт #${productId}`
    }
    
    return {
      batches,
      activeBatches,
      products,
      form,
      statisticsData,
      createBatch,
      closeBatch,
      closeStatistics,
      viewBatchDetails,
      getProductName
    }
  }
}
</script>
