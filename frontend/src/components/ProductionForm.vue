<template>
  <div class="p-6">
    <h2 class="text-3xl font-bold mb-2">⚙️ Производство</h2>
    <p class="text-slate-600 mb-6">Ежедневный отчёт рабочих</p>

    <div v-if="!activeBatch" class="card text-center" style="padding: 3rem;">
      <p class="text-slate-500 text-lg">⚠️ Нет активной партии</p>
      <p class="text-sm text-slate-400 mt-2">Создайте партию в разделе "Партии"</p>
    </div>

    <div v-else>
      <div class="card mb-6">
        <h3 class="text-xl font-bold mb-4">📅 Сегодня: {{ today }}</h3>
        <p class="text-sm text-slate-600 mb-4">Активная партия: {{ activeBatch.quantity_kg.toLocaleString() }} кг</p>
        
        <div class="mb-4">
          <label>Этап</label>
          <select v-model="stage">
            <option value="1">Этап 1 (Курпа → Продукты)</option>
            <option value="2">Этап 2 (Переработка продукции)</option>
          </select>
        </div>

        <div v-if="stage === '2'" class="mb-4">
          <label>Входной продукт</label>
          <select v-model="inputProductId" @change="checkStock">
            <option value="">Выберите продукт</option>
            <option v-for="p in products.filter(p => p.stage === 1)" :key="p.id" :value="p.id">
              {{ p.name }}
            </option>
          </select>
          
          <!-- Показываем доступное количество -->
          <div v-if="inputProductId && availableStock !== null" class="mt-2 p-3 rounded-lg" 
               :class="availableStock > 0 ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'">
            <p class="text-sm font-semibold" :class="availableStock > 0 ? 'text-green-700' : 'text-red-700'">
              {{ availableStock > 0 ? '✓' : '⚠️' }} На складе: {{ availableStock.toLocaleString() }} кг
            </p>
            <p v-if="availableStock === 0" class="text-xs text-red-600 mt-1">
              Продукт отсутствует на складе. Сначала создайте производство этапа 1.
            </p>
            <p v-else-if="getTotalProduced() > availableStock" class="text-xs text-red-600 mt-1">
              ⚠️ Недостаточно продукта! Требуется: {{ getTotalProduced().toLocaleString() }} кг
            </p>
          </div>
        </div>

        <h4 class="font-bold mb-3">📦 Полученная продукция</h4>
        <div class="space-y-4">
          <div v-for="(output, index) in outputs" :key="index" class="p-4 rounded-lg border-2 border-slate-200">
            <div class="flex justify-between items-start mb-3">
              <div>
                <select v-model="output.product_id" class="font-bold text-lg mb-2">
                  <option value="">Выберите продукт</option>
                  <option v-for="p in products.filter(p => p.stage === parseInt(stage))" :key="p.id" :value="p.id">
                    {{ p.name }} ({{ p.bag_weight_kg }} кг/мешок)
                  </option>
                </select>
              </div>
              <button @click="removeOutput(index)" class="text-red-600 font-bold">✕</button>
            </div>
            
            <div class="grid gap-3" style="grid-template-columns: repeat(3, 1fr);">
              <div>
                <label class="text-sm font-medium text-slate-600 mb-1">Мешков</label>
                <input type="number" v-model="output.bags_count" min="0">
              </div>
              <div>
                <label class="text-sm font-medium text-slate-600 mb-1">Остаток (кг)</label>
                <input type="number" v-model="output.remainder_kg" min="0" step="0.1">
              </div>
              <div class="flex items-end">
                <div class="p-3 bg-slate-100 rounded-lg w-full text-center">
                  <p class="text-xs text-slate-600">Итого</p>
                  <p class="font-bold">{{ getTotalKg(output) }} кг</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <button @click="addOutput" class="btn-secondary mt-4">+ Добавить продукт</button>
      </div>

      <div v-if="outputs.length > 0" class="card mb-6">
        <h3 class="text-xl font-bold mb-4">📊 Сводка</h3>
        <p class="text-2xl font-bold text-blue-600">Всего: {{ getTotalProduced() }} кг</p>
        <div class="mt-4 space-y-2">
          <template v-for="(output, index) in outputs" :key="index">
            <div v-if="output.product_id">
              <div class="flex justify-between">
                <span>{{ getProductName(output.product_id) }}</span>
                <span class="font-bold">{{ getTotalKg(output) }} кг ({{ getPercent(output) }}%)</span>
              </div>
            </div>
          </template>
        </div>
      </div>

      <button class="btn-primary" @click="submitReport" :disabled="outputs.length === 0">
        ✅ Отправить отчёт
      </button>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, computed, watch } from 'vue'
import { useBatchStore } from '../stores/batches'
import { useProductStore } from '../stores/products'
import { useProductionStore } from '../stores/production'
import { storeToRefs } from 'pinia'
import api from '../services/api'

export default {
  name: 'ProductionForm',
  setup() {
    const batchStore = useBatchStore()
    const productStore = useProductStore()
    const productionStore = useProductionStore()
    
    const { activeBatch } = storeToRefs(batchStore)
    const { products } = storeToRefs(productStore)
    
    const today = ref(new Date().toISOString().split('T')[0])
    const stage = ref('1')
    const inputProductId = ref('')
    const availableStock = ref(null)
    
    const outputs = ref([
      { product_id: '', bags_count: 0, remainder_kg: 0 }
    ])
    
    const STORAGE_KEY = 'production_form_data'
    
    // Восстановить данные из localStorage при монтировании
    const loadFromStorage = () => {
      try {
        const saved = localStorage.getItem(STORAGE_KEY)
        if (saved) {
          const data = JSON.parse(saved)
          today.value = data.date || today.value
          stage.value = data.stage || '1'
          // activeBatch is from store, not directly persisted
          inputProductId.value = data.input_product_id || ''
          outputs.value = data.outputs || [{ product_id: '', bags_count: 0, remainder_kg: 0 }]
        }
      } catch (error) {
        console.error('Error loading form data from storage:', error)
      }
    }
    
    // Сохранить данные в localStorage
    const saveToStorage = () => {
      try {
        const data = {
          date: today.value,
          stage: stage.value,
          // batch_id: activeBatch.value ? activeBatch.value.id : null, // activeBatch is from store, not directly persisted
          input_product_id: inputProductId.value,
          outputs: outputs.value
        }
        localStorage.setItem(STORAGE_KEY, JSON.stringify(data))
      } catch (error) {
        console.error('Error saving form data to storage:', error)
      }
    }
    
    // Очистить localStorage после успешного сохранения
    const clearStorage = () => {
      localStorage.removeItem(STORAGE_KEY)
    }
    
    // Проверить доступное количество на складе
    const checkStock = async () => {
      if (!inputProductId.value || stage.value !== '2') {
        availableStock.value = null
        return
      }
      
      try {
        const response = await api.getProductStock(inputProductId.value)
        availableStock.value = response.data.available_kg
      } catch (error) {
        console.error('Error checking stock:', error)
        availableStock.value = 0
      }
    }
    
    // Следить за изменениями и сохранять
    watch([today, stage, inputProductId, outputs], saveToStorage, { deep: true })
    
    // Следить за изменениями outputs для обновления предупреждения
    watch(outputs, () => {
      if (stage.value === '2' && inputProductId.value) {
        // Триггерим пересчет компонента
      }
    }, { deep: true })
    
    const addOutput = () => {
      outputs.value.push({ product_id: '', bags_count: 0, remainder_kg: 0 })
    }
    
    const removeOutput = (index) => {
      outputs.value.splice(index, 1)
    }
    
    const getProduct = (productId) => {
      return products.value.find(p => p.id === parseInt(productId))
    }
    
    const getProductName = (productId) => {
      const p = getProduct(productId)
      return p ? p.name : ''
    }
    
    const getTotalKg = (output) => {
      const product = getProduct(output.product_id)
      if (!product) return 0
      const bagWeight = product.bag_weight_kg || 0
      return (parseInt(output.bags_count) * bagWeight) + parseFloat(output.remainder_kg || 0)
    }
    
    const getTotalProduced = () => {
      return outputs.value.reduce((sum, output) => sum + getTotalKg(output), 0)
    }
    
    const getPercent = (output) => {
      const total = getTotalProduced()
      if (total === 0) return 0
      return ((getTotalKg(output) / total) * 100).toFixed(1)
    }
    
    const submitReport = async () => {
      try {
        const data = {
          batch_id: stage.value === '1' ? activeBatch.value.id : null,
          date: today.value,
          stage: parseInt(stage.value),
          input_product_id: stage.value === '2' ? parseInt(inputProductId.value) : null,
          outputs: outputs.value.filter(o => o.product_id).map(o => ({
            product_id: parseInt(o.product_id),
            bags_count: parseInt(o.bags_count) || 0,
            remainder_kg: parseFloat(o.remainder_kg) || 0
          }))
        }
        
        await productionStore.createProductionRun(data)
        alert('Отчёт успешно отправлен!')
        
        // Reset form and clear storage
        outputs.value = [{ product_id: '', bags_count: 0, remainder_kg: 0 }]
        inputProductId.value = ''
        clearStorage()
      } catch (err) {
        console.error('Error submitting report:', err)
        alert('Ошибка при отправке отчёта')
      }
    }
    
    onMounted(async () => {
      await batchStore.fetchActiveBatch()
      await productStore.fetchProducts()
      loadFromStorage()  // Восстановить данные после загрузки данных
      if (inputProductId.value) {
        checkStock()  // Проверить склад при загрузке
      }
    })
    
    return {
      activeBatch,
      products,
      today,
      stage,
      inputProductId,
      availableStock,
      outputs,
      addOutput,
      removeOutput,
      getProductName,
      getTotalKg,
      getTotalProduced,
      getPercent,
      submitReport,
      checkStock
    }
  }
}
</script>
