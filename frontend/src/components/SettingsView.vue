<template>
  <div class="p-6" style="max-width: 1200px; margin: 0 auto;">
    <h2 class="text-3xl font-bold mb-2">⚙️ Настройки производства</h2>
    <p class="text-slate-600 mb-6">Конфигурация продукции и параметров</p>
    
    <div v-if="loading" class="card text-center p-8">
      <p class="text-slate-500">Загрузка настроек...</p>
    </div>
    
    <div v-else-if="settings">
      <!-- Настройка продукции -->
      <div class="card mb-6">
        <h3 class="text-xl font-bold mb-4">📦 Настройка продукции</h3>
        
        <div class="space-y-4">
          <div v-for="(product, index) in settings.products_config" :key="index"
               class="p-4 rounded-lg border-2"
               :class="product.constant_price ? 'border-orange-300 bg-orange-50' : 'border-slate-200 bg-white'">
            <div class="flex justify-between items-center mb-3">
              <h4 class="font-bold text-lg">{{ product.name }}</h4>
              <label class="flex items-center gap-2 cursor-pointer">
                <input type="checkbox" v-model="product.constant_price">
                <span class="text-sm" :class="product.constant_price ? 'text-orange-600 font-medium' : 'text-slate-600'">
                  🔒 Константная цена
                </span>
              </label>
            </div>
            
            <div class="grid gap-4" style="grid-template-columns: repeat(3, 1fr);">
              <!-- Вес мешка -->
              <div>
                <label class="text-sm font-medium text-slate-600 mb-1">Вес мешка (кг)</label>
                <input type="number" v-model.number="product.bag_weight" min="1"
                       class="w-full" style="padding: 0.5rem;">
              </div>
              
              <!-- Целевой процент -->
              <div>
                <label class="text-sm font-medium text-slate-600 mb-1">
                  Целевой процент: <strong class="text-blue-600">{{ product.target_percent.toFixed(1) }}%</strong>
                </label>
                <input type="range" v-model.number="product.target_percent" 
                       min="0" max="100" step="0.5" class="w-full">
                <div class="flex justify-between text-xs text-slate-600 mt-1">
                  <span>0%</span><span>50%</span><span>100%</span>
                </div>
              </div>
              
              <!-- Цена продажи -->
              <div>
                <label class="text-sm font-medium text-slate-600 mb-1">Цена продажи (₸/кг)</label>
                <input type="number" v-model.number="product.sale_price" min="0"
                       class="w-full" style="padding: 0.5rem;">
              </div>
            </div>
          </div>
        </div>
        
        <!-- Сумма процентов -->
        <div class="mt-4 p-4 rounded-lg" 
             :class="totalPercent > 100 ? 'bg-red-50 border border-red-200' : 'bg-blue-50 border border-blue-200'">
          <p class="text-sm font-semibold" :class="totalPercent > 100 ? 'text-red-700' : 'text-blue-700'">
            {{ totalPercent > 100 ? '⚠️' : 'ℹ️' }} Сумма процентов: {{ totalPercent.toFixed(1) }}%
            <span v-if="totalPercent <= 100"> (осталось {{ (100 - totalPercent).toFixed(1) }}% на потери)</span>
            <span v-else class="text-red-600"> - превышает 100%!</span>
          </p>
        </div>
      </div>
      
      <!-- Производственные параметры -->
      <div class="card mb-6">
        <h3 class="text-xl font-bold mb-4">⚙️ Производственные параметры</h3>
        
        <div class="grid gap-4" style="grid-template-columns: repeat(3, 1fr);">
          <div>
            <label>Overhead этап 1 (₸/кг)</label>
            <input type="number" v-model.number="settings.overhead_stage1" min="0" step="0.1">
          </div>
          
          <div>
            <label>Overhead этап 2 (₸/кг)</label>
            <input type="number" v-model.number="settings.overhead_stage2" min="0" step="0.1">
          </div>
          
          <div>
            <label>Ожидаемые потери (%)</label>
            <input type="number" v-model.number="settings.expected_loss_percent" min="0" max="100" step="0.1">
          </div>
        </div>
      </div>
      
      <!-- Заметки -->
      <div class="card mb-6">
        <h3 class="text-xl font-bold mb-4">📝 Заметки</h3>
        <textarea v-model="settings.notes" 
                  placeholder="Дополнительные заметки о настройках..."
                  rows="3"
                  class="w-full p-3 border-2 border-slate-200 rounded-lg"
                  style="resize: vertical;"></textarea>
      </div>
      
      <!-- Кнопка сохранения -->
      <div class="flex justify-end gap-3">
        <button @click="resetSettings" class="btn-secondary">
          🔄 Сбросить
        </button>
        <button @click="saveSettings" class="btn-primary" :disabled="saving || totalPercent > 100">
          {{ saving ? '💾 Сохранение...' : '💾 Сохранить настройки' }}
        </button>
      </div>
      
      <div v-if="saveMessage" class="mt-4 p-4 rounded-lg"
           :class="saveSuccess ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'">
        {{ saveMessage }}
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useSettingsStore } from '../stores/settings'
import { storeToRefs } from 'pinia'

export default {
  name: 'SettingsView',
  setup() {
    const settingsStore = useSettingsStore()
    const { production: settings, loading } = storeToRefs(settingsStore)
    
    const saving = ref(false)
    const saveMessage = ref('')
    const saveSuccess = ref(false)
    
    const totalPercent = computed(() => {
      if (!settings.value || !settings.value.products_config) return 0
      return settings.value.products_config.reduce((sum, p) => sum + p.target_percent, 0)
    })
    
    const saveSettings = async () => {
      if (totalPercent.value > 100) {
        saveMessage.value = '⚠️ Сумма процентов не может превышать 100%'
        saveSuccess.value = false
        return
      }
      
      saving.value = true
      saveMessage.value = ''
      
      try {
        await settingsStore.updateProductionSettings(settings.value)
        saveMessage.value = '✅ Настройки успешно сохранены!'
        saveSuccess.value = true
        
        setTimeout(() => {
          saveMessage.value = ''
        }, 3000)
      } catch (error) {
        saveMessage.value = '❌ Ошибка при сохранении: ' + error.message
        saveSuccess.value = false
      } finally {
        saving.value = false
      }
    }
    
    const resetSettings = async () => {
      if (confirm('Сбросить все изменения?')) {
        await settingsStore.fetchProductionSettings()
        saveMessage.value = ''
      }
    }
    
    onMounted(() => {
      settingsStore.fetchProductionSettings()
    })
    
    return {
      settings,
      loading,
      saving,
      saveMessage,
      saveSuccess,
      totalPercent,
      saveSettings,
      resetSettings
    }
  }
}
</script>
