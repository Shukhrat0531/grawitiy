<template>
  <div class="p-6" style="max-width: 1200px; margin: 0 auto;">
    <div class="flex justify-between items-center mb-6">
      <div>
        <h2 class="text-3xl font-bold mb-2">💸 Прочие расходы</h2>
        <p class="text-slate-600">Учет дополнительных расходов предприятия</p>
      </div>
      <button @click="showForm = !showForm" class="btn-primary">
        {{ showForm ? '❌ Отмена' : '+ Добавить расход' }}
      </button>
    </div>
    
    <!-- Форма добавления -->
    <div v-if="showForm" class="card mb-6">
      <h3 class="text-xl font-bold mb-4">{{ editingExpense ? 'Редактировать расход' : 'Новый расход' }}</h3>
      
      <div class="grid gap-4" style="grid-template-columns: repeat(2, 1fr);">
        <div>
          <label>Дата</label>
          <input type="date" v-model="formData.date" required>
        </div>
        
        <div>
          <label>Сумма (₸)</label>
          <input type="number" v-model.number="formData.amount" min="0" step="0.01" required>
        </div>
        
        <div class="col-span-2">
          <label>Описание расхода</label>
          <input type="text" v-model="formData.description" 
                 placeholder="Ремонт оборудования, транспортные расходы..." required>
        </div>
        
        <div>
          <label>Категория (опционально)</label>
          <select v-model="formData.category">
            <option value="">Без категории</option>
            <option value="Maintenance">Обслуживание</option>
            <option value="Transport">Транспорт</option>
            <option value="Utilities">Коммунальные услуги</option>
            <option value="Supplies">Расходные материалы</option>
            <option value="Other">Прочее</option>
          </select>
        </div>
        
        <div class="col-span-2">
          <label>Заметки (опционально)</label>
          <textarea v-model="formData.notes" rows="2" 
                    placeholder="Дополнительная информация..."></textarea>
        </div>
      </div>
      
      <div class="flex justify-end gap-3 mt-4">
        <button @click="cancelForm" class="btn-secondary">Отмена</button>
        <button @click="saveExpense" class="btn-primary">
          {{ editingExpense ? 'Сохранить' : 'Создать' }}
        </button>
      </div>
    </div>
    
    <!-- Сводка -->
    <div v-if="expensesStore.summary" class="card mb-6" style="background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);">
      <h3 class="text-xl font-bold mb-4">📊 Общая сумма расходов</h3>
      <div class="grid gap-4" style="grid-template-columns: repeat(2, 1fr);">
        <div class="p-4 rounded-lg bg-white">
          <p class="text-sm text-slate-600 mb-1">Всего расходов</p>
          <p class="text-2xl font-bold">{{ expensesStore.summary.count }}</p>
        </div>
        <div class="p-4 rounded-lg bg-white">
          <p class="text-sm text-slate-600 mb-1">Общая сумма</p>
          <p class="text-2xl font-bold text-red-600">-{{ expensesStore.summary.total_amount.toLocaleString() }} ₸</p>
        </div>
      </div>
    </div>
    
    <!-- Список расходов -->
    <div class="card">
      <h3 class="text-xl font-bold mb-4">📋 Список расходов</h3>
      
      <div v-if="expensesStore.loading" class="text-center p-8">
        <p class="text-slate-500">Загрузка...</p>
      </div>
      
      <div v-else-if="expensesStore.expenses.length === 0" class="text-center p-8">
        <p class="text-slate-500">Нет расходов</p>
      </div>
      
      <div v-else class="space-y-3">
        <div v-for="expense in expensesStore.expenses" :key="expense.id"
             class="p-4 rounded-lg border-2 border-slate-200 hover:border-red-300 transition">
          <div class="flex justify-between items-start mb-2">
            <div class="flex-1">
              <div class="flex items-center gap-2 mb-1">
                <h4 class="font-bold">{{ expense.description }}</h4>
                <span v-if="expense.category" class="text-xs px-2 py-1 bg-slate-100 text-slate-700 rounded">
                  {{ getCategoryLabel(expense.category) }}
                </span>
              </div>
              <p class="text-sm text-slate-600">📅 {{ formatDate(expense.date) }}</p>
            </div>
            
            <div class="text-right">
              <p class="text-2xl font-bold text-red-600">-{{ expense.amount.toLocaleString() }} ₸</p>
            </div>
          </div>
          
          <div v-if="expense.notes" class="mt-2 p-2 bg-slate-50 rounded text-sm">
            💬 {{ expense.notes }}
          </div>
          
          <div class="flex justify-end gap-2 mt-3">
            <button @click="editExpense(expense)" class="text-sm px-3 py-1 bg-blue-100 text-blue-700 rounded hover:bg-blue-200">
              ✏️ Изменить
            </button>
            <button @click="deleteExpenseConfirm(expense)" class="text-sm px-3 py-1 bg-red-100 text-red-700 rounded hover:bg-red-200">
              🗑️ Удалить
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useOtherExpensesStore } from '../stores/otherExpenses'

export default {
  name: 'OtherExpensesView',
  setup() {
    const expensesStore = useOtherExpensesStore()
    const showForm = ref(false)
    const editingExpense = ref(null)
    const formData = ref({
      date: new Date().toISOString().split('T')[0],
      description: '',
      amount: 0,
      category: '',
      notes: ''
    })
    
    const categoryLabels = {
      'Maintenance': 'Обслуживание',
      'Transport': 'Транспорт',
      'Utilities': 'Коммунальные',
      'Supplies': 'Материалы',
      'Other': 'Прочее'
    }
    
    const getCategoryLabel = (category) => categoryLabels[category] || category
    
    const formatDate = (dateStr) => {
      const date = new Date(dateStr)
      return date.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' })
    }
    
    const resetForm = () => {
      formData.value = {
        date: new Date().toISOString().split('T')[0],
        description: '',
        amount: 0,
        category: '',
        notes: ''
      }
      editingExpense.value = null
    }
    
    const cancelForm = () => {
      showForm.value = false
      resetForm()
    }
    
    const saveExpense = async () => {
      try {
        // Подготовка данных: пустые строки в null
        const dataToSend = {
          ...formData.value,
          category: formData.value.category || null,
          notes: formData.value.notes || null
        }
        
        if (editingExpense.value) {
          await expensesStore.updateOtherExpense(editingExpense.value.id, dataToSend)
        } else {
          await expensesStore.createOtherExpense(dataToSend)
        }
        
        await expensesStore.fetchOtherExpensesSummary()
        cancelForm()
      } catch (error) {
        alert('Ошибка при сохранении: ' + error.message)
      }
    }
    
    const editExpense = (expense) => {
      formData.value = {
        date: expense.date,
        description: expense.description,
        amount: expense.amount,
        category: expense.category || '',
        notes: expense.notes || ''
      }
      editingExpense.value = expense
      showForm.value = true
    }
    
    const deleteExpenseConfirm = async (expense) => {
      if (confirm(`Удалить расход "${expense.description}"?`)) {
        await expensesStore.deleteOtherExpense(expense.id)
        await expensesStore.fetchOtherExpensesSummary()
      }
    }
    
    onMounted(async () => {
      await expensesStore.fetchOtherExpenses()
      await expensesStore.fetchOtherExpensesSummary()
    })
    
    return {
      expensesStore,
      showForm,
      formData,
      editingExpense,
      getCategoryLabel,
      formatDate,
      cancelForm,
      saveExpense,
      editExpense,
      deleteExpenseConfirm
    }
  }
}
</script>
