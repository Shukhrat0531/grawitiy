<template>
  <div class="p-6">
    <h2 class="text-3xl font-bold mb-2">📦 Продукты</h2>
    <p class="text-slate-600 mb-6">Управление номенклатурой продуктов</p>

    <!-- Create product form -->
    <div class="card mb-6">
      <h3 class="text-xl font-bold mb-4">{{ editMode ? 'Редактировать продукт' : 'Добавить новый продукт' }}</h3>
      <div class="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <div>
          <label>Название</label>
          <input type="text" v-model="form.name" placeholder="Например: Мука 1 сорт">
        </div>
        <div>
          <label>Вес мешка (кг)</label>
          <input type="number" v-model="form.bag_weight_kg" placeholder="50">
        </div>
        <div>
          <label>Цена продажи (₸/кг)</label>
          <input type="number" v-model="form.sale_price" placeholder="260">
        </div>
        <div>
          <label>Этап</label>
          <select v-model="form.stage">
            <option value="1">Этап 1</option>
            <option value="2">Этап 2</option>
          </select>
        </div>
      </div>
      <div class="mt-4 flex gap-3">
        <button class="btn-primary" @click="saveProduct">
          {{ editMode ? 'Сохранить' : 'Добавить' }}
        </button>
        <button v-if="editMode" class="btn-secondary" @click="cancelEdit">
          Отмена
        </button>
      </div>
    </div>

    <!-- Products list -->
    <div class="card">
      <h3 class="text-xl font-bold mb-4">Список продуктов</h3>
      
      <div v-if="loading" class="text-center p-4">Загрузка...</div>
      <div v-else-if="error" class="text-red-600 p-4">{{ error }}</div>
      
      <table v-else-if="products.length > 0">
        <thead>
          <tr>
            <th>Название</th>
            <th>Вес мешка (кг)</th>
            <th>Цена (₸/кг)</th>
            <th>Этап</th>
            <th>Действия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="product in products" :key="product.id">
            <td>{{ product.name }}</td>
            <td>{{ product.bag_weight_kg || 'Без мешка' }}</td>
            <td>{{ product.sale_price }}</td>
            <td>Этап {{ product.stage }}</td>
            <td>
              <button class="btn-secondary" @click="editProduct(product)" style="padding: 0.5rem 1rem; margin-right: 0.5rem;">
                Изменить
              </button>
              <button class="btn-secondary" @click="deleteProduct(product.id)" style="padding: 0.5rem 1rem; background: #dc2626;">
                Удалить
              </button>
            </td>
          </tr>
        </tbody>
      </table>
      
      <div v-else class="text-center p-4 text-slate-500">
        Нет продуктов. Добавьте первый продукт.
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useProductStore } from '../stores/products'
import { storeToRefs } from 'pinia'

export default {
  name: 'ProductsView',
  setup() {
    const productStore = useProductStore()
    const { products, loading, error } = storeToRefs(productStore)
    
    const form = ref({
      name: '',
      bag_weight_kg: null,
      sale_price: 0,
      stage: 1
    })
    
    const editMode = ref(false)
    const editingId = ref(null)
    
    const resetForm = () => {
      form.value = {
        name: '',
        bag_weight_kg: null,
        sale_price: 0,
        stage: 1
      }
      editMode.value = false
      editingId.value = null
    }
    
    const saveProduct = async () => {
      try {
        const data = {
          ...form.value,
          bag_weight_kg: form.value.bag_weight_kg ? parseFloat(form.value.bag_weight_kg) : null,
          sale_price: parseFloat(form.value.sale_price),
          stage: parseInt(form.value.stage)
        }
        
        if (editMode.value) {
          await productStore.updateProduct(editingId.value, data)
        } else {
          await productStore.createProduct(data)
        }
        resetForm()
      } catch (err) {
        console.error('Error saving product:', err)
      }
    }
    
    const editProduct = (product) => {
      form.value = { ...product }
      editMode.value = true
      editingId.value = product.id
    }
    
    const cancelEdit = () => {
      resetForm()
    }
    
    const deleteProduct = async (id) => {
      if (confirm('Удалить этот продукт?')) {
        await productStore.deleteProduct(id)
      }
    }
    
    onMounted(() => {
      productStore.fetchProducts()
    })
    
    return {
      products,
      loading,
      error,
      form,
      editMode,
      saveProduct,
      editProduct,
      cancelEdit,
      deleteProduct
    }
  }
}
</script>
