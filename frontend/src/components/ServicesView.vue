<template>
  <div class="p-6" style="max-width: 1200px; margin: 0 auto;">
    <div class="flex justify-between items-center mb-6">
      <div>
        <h2 class="text-3xl font-bold mb-2">🛠️ Услуги</h2>
        <p class="text-slate-600">Учет услуг по переработке сырья клиентов</p>
      </div>
      <button @click="showForm = !showForm" class="btn-primary">
        {{ showForm ? '❌ Отмена' : '+ Добавить услугу' }}
      </button>
    </div>
    
    <!-- Форма добавления -->
    <div v-if="showForm" class="card mb-6">
      <h3 class="text-xl font-bold mb-4">{{ editingService ? 'Редактировать услугу' : 'Новая услуга' }}</h3>
      
      <div class="grid gap-4" style="grid-template-columns: repeat(2, 1fr);">
        <div>
          <label>Дата</label>
          <input type="date" v-model="formData.date" required>
        </div>
        
        <div>
          <label>Статус</label>
          <select v-model="formData.status">
            <option value="completed">Завершено</option>
            <option value="in_progress">В процессе</option>
          </select>
        </div>
        
        <div class="col-span-2">
          <label>Описание услуги</label>
          <input type="text" v-model="formData.description" 
                 placeholder="Переработка курпы для ТОО Астана" required>
        </div>
        
        <div>
          <label>Количество (кг)</label>
          <input type="number" v-model.number="formData.quantity_kg" min="0" step="0.1" required>
        </div>
        
        <div>
          <label>Цена за кг (₸)</label>
          <input type="number" v-model.number="formData.price_per_kg" min="0" step="0.1" required>
        </div>
        
        <div>
          <label>Себестоимость за кг (₸)</label>
          <input type="number" v-model.number="formData.cost_per_kg" min="0" step="0.1" required>
        </div>
        
        <div>
          <label>Прибыль за кг (₸)</label>
          <input type="number" :value="profitPerKg" disabled 
                 style="background: #f1f5f9; color: #0f172a; font-weight: 600;">
        </div>
        
        <div class="col-span-2">
          <label>Заметки (опционально)</label>
          <textarea v-model="formData.notes" rows="2" 
                    placeholder="Дополнительная информация..."></textarea>
        </div>
      </div>
      
      <!-- Расчеты -->
      <div class="mt-4 p-4 rounded-lg bg-blue-50 border border-blue-200">
        <div class="grid gap-3" style="grid-template-columns: repeat(3, 1fr);">
          <div>
            <p class="text-sm text-slate-600">Выручка</p>
            <p class="text-xl font-bold text-blue-600">{{ totalRevenue.toLocaleString() }} ₸</p>
          </div>
          <div>
            <p class="text-sm text-slate-600">Себестоимость</p>
            <p class="text-xl font-bold text-slate-600">{{ totalCost.toLocaleString() }} ₸</p>
          </div>
          <div>
            <p class="text-sm text-slate-600">Прибыль</p>
            <p class="text-xl font-bold text-green-600">{{ totalProfit.toLocaleString() }} ₸</p>
          </div>
        </div>
      </div>
      
      <div class="flex justify-end gap-3 mt-4">
        <button @click="cancelForm" class="btn-secondary">Отмена</button>
        <button @click="saveService" class="btn-primary">
          {{ editingService ? 'Сохранить' : 'Создать' }}
        </button>
      </div>
    </div>
    
    <!-- Сводка -->
    <div v-if="servicesStore.summary" class="card mb-6" style="background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);">
      <h3 class="text-xl font-bold mb-4">📊 Сводка</h3>
      <div class="grid gap-4" style="grid-template-columns: repeat(4, 1fr);">
        <div class="p-4 rounded-lg bg-white">
          <p class="text-sm text-slate-600 mb-1">Всего услуг</p>
          <p class="text-2xl font-bold">{{ servicesStore.summary.count }}</p>
        </div>
        <div class="p-4 rounded-lg bg-white">
          <p class="text-sm text-slate-600 mb-1">Выручка</p>
          <p class="text-2xl font-bold text-blue-600">{{ servicesStore.summary.total_revenue.toLocaleString() }} ₸</p>
        </div>
        <div class="p-4 rounded-lg bg-white">
          <p class="text-sm text-slate-600 mb-1">Себестоимость</p>
          <p class="text-2xl font-bold text-slate-600">{{ servicesStore.summary.total_cost.toLocaleString() }} ₸</p>
        </div>
        <div class="p-4 rounded-lg bg-white">
          <p class="text-sm text-slate-600 mb-1">Прибыль</p>
          <p class="text-2xl font-bold text-green-600">{{ servicesStore.summary.total_profit.toLocaleString() }} ₸</p>
        </div>
      </div>
    </div>
    
    <!-- Список услуг -->
    <div class="card">
      <h3 class="text-xl font-bold mb-4">📋 Список услуг</h3>
      
      <div v-if="servicesStore.loading" class="text-center p-8">
        <p class="text-slate-500">Загрузка...</p>
      </div>
      
      <div v-else-if="servicesStore.services.length === 0" class="text-center p-8">
        <p class="text-slate-500">Нет услуг. Добавьте первую!</p>
      </div>
      
      <div v-else class="space-y-3">
        <div v-for="service in servicesStore.services" :key="service.id"
             class="p-4 rounded-lg border-2 border-slate-200 hover:border-blue-300 transition">
          <div class="flex justify-between items-start mb-2">
            <div class="flex-1">
              <div class="flex items-center gap-2 mb-1">
                <h4 class="font-bold">{{ service.description }}</h4>
                <span class="text-xs px-2 py-1 rounded"
                      :class="service.status === 'completed' ? 'bg-green-100 text-green-700' : 'bg-orange-100 text-orange-700'">
                  {{ service.status === 'completed' ? '✓ Завершено' : '⏳ В процессе' }}
                </span>
              </div>
              <p class="text-sm text-slate-600">📅 {{ formatDate(service.date) }}</p>
              <p class="text-sm text-slate-600 mt-1">
                {{ service.quantity_kg.toLocaleString() }} кг × {{ service.price_per_kg }} ₸/кг
              </p>
            </div>
            
            <div class="text-right">
              <p class="text-sm text-slate-600">Выручка</p>
              <p class="text-lg font-bold text-blue-600">{{ service.total_revenue.toLocaleString() }} ₸</p>
              <p class="text-sm text-green-600 mt-1">Прибыль: {{ service.profit.toLocaleString() }} ₸</p>
            </div>
          </div>
          
          <div v-if="service.notes" class="mt-2 p-2 bg-slate-50 rounded text-sm">
            💬 {{ service.notes }}
          </div>
          
          <div class="flex justify-end gap-2 mt-3">
            <button @click="editService(service)" class="text-sm px-3 py-1 bg-blue-100 text-blue-700 rounded hover:bg-blue-200">
              ✏️ Изменить
            </button>
            <button @click="deleteServiceConfirm(service)" class="text-sm px-3 py-1 bg-red-100 text-red-700 rounded hover:bg-red-200">
              🗑️ Удалить
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useServicesStore } from '../stores/services'

export default {
  name: 'ServicesView',
  setup() {
    const servicesStore = useServicesStore()
    const showForm = ref(false)
    const editingService = ref(null)
    const formData = ref({
      date: new Date().toISOString().split('T')[0],
      description: '',
      quantity_kg: 0,
      price_per_kg: 30,
      cost_per_kg: 13,
      status: 'completed',
      notes: ''
    })
    
    const profitPerKg = computed(() => formData.value.price_per_kg - formData.value.cost_per_kg)
    const totalRevenue = computed(() => formData.value.quantity_kg * formData.value.price_per_kg)
    const totalCost = computed(() => formData.value.quantity_kg * formData.value.cost_per_kg)
    const totalProfit = computed(() => totalRevenue.value - totalCost.value)
    
    const formatDate = (dateStr) => {
      const date = new Date(dateStr)
      return date.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' })
    }
    
    const resetForm = () => {
      formData.value = {
        date: new Date().toISOString().split('T')[0],
        description: '',
        quantity_kg: 0,
        price_per_kg: 30,
        cost_per_kg: 13,
        status: 'completed',
        notes: ''
      }
      editingService.value = null
    }
    
    const cancelForm = () => {
      showForm.value = false
      resetForm()
    }
    
    const saveService = async () => {
      try {
        // Подготовка данных: пустые строки в null
        const dataToSend = {
          ...formData.value,
          notes: formData.value.notes || null
        }
        
        if (editingService.value) {
          await servicesStore.updateService(editingService.value.id, dataToSend)
        } else {
          await servicesStore.createService(dataToSend)
        }
        
        await servicesStore.fetchServicesSummary()
        cancelForm()
      } catch (error) {
        alert('Ошибка при сохранении: ' + error.message)
      }
    }
    
    const editService = (service) => {
      formData.value = {
        date: service.date,
        description: service.description,
        quantity_kg: service.quantity_kg,
        price_per_kg: service.price_per_kg,
        cost_per_kg: service.cost_per_kg,
        status: service.status,
        notes: service.notes || ''
      }
      editingService.value = service
      showForm.value = true
    }
    
    const deleteServiceConfirm = async (service) => {
      if (confirm(`Удалить услугу "${service.description}"?`)) {
        await servicesStore.deleteService(service.id)
        await servicesStore.fetchServicesSummary()
      }
    }
    
    onMounted(async () => {
      await servicesStore.fetchServices()
      await servicesStore.fetchServicesSummary()
    })
    
    return {
      servicesStore,
      showForm,
      formData,
      editingService,
      profitPerKg,
      totalRevenue,
      totalCost,
      totalProfit,
      formatDate,
      cancelForm,
      saveService,
      editService,
      deleteServiceConfirm
    }
  }
}
</script>
