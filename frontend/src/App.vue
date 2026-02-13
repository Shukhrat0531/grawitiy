<template>
  <div class="flex min-h-screen">
    <!-- Sidebar -->
    <div class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <!-- Toggle button -->
      <button @click="toggleSidebar" class="toggle-btn" title="Свернуть/развернуть меню">
        {{ sidebarCollapsed ? '☰' : '←' }}
      </button>
      
      <div class="mb-6">
        <h1 v-if="!sidebarCollapsed" class="text-2xl font-bold mb-2">🌾 MillERP</h1>
        <h1 v-else class="text-2xl font-bold mb-2">🌾</h1>
        <p v-if="!sidebarCollapsed" class="text-sm text-slate-400">Система управления</p>
      </div>
      
      <nav class="flex-1">
        <a 
          v-for="item in menuItems"
          :key="item.name"
          @click="currentView = item.view"
          class="sidebar-link"
          :class="{ active: currentView === item.view }"
          :title="item.name"
        >
          <span class="icon">{{ item.icon }}</span>
          <span v-if="!sidebarCollapsed" class="label">{{ item.name }}</span>
        </a>
      </nav>
      
      <div v-if="!sidebarCollapsed" class="border-t border-slate-700 p-4">
        <p class="text-white">Директор</p>
      </div>
    </div>

    <!-- Main content -->
    <div class="flex-1 overflow-auto">
      <component :is="currentComponent" />
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import Dashboard from './components/Dashboard.vue'
import ProductsView from './components/ProductsView.vue'
import BatchesView from './components/BatchesView.vue'
import ProductionForm from './components/ProductionForm.vue'
import DraftCalculator from './components/DraftCalculator.vue'
import AnalyticsView from './components/AnalyticsView.vue'
import SettingsView from './components/SettingsView.vue'
import ServicesView from './components/ServicesView.vue'
import OtherExpensesView from './components/OtherExpensesView.vue'

export default {
  name: 'App',
  components: {
    Dashboard,
    ProductsView,
    BatchesView,
    ProductionForm,
    DraftCalculator,
    AnalyticsView,
    SettingsView,
    ServicesView,
    OtherExpensesView
  },
  setup() {
    const currentView = ref('dashboard')
    const sidebarCollapsed = ref(false)
    
    const menuItems = [
      { name: 'Дашборд', view: 'dashboard', icon: '📊' },
      { name: 'Аналитика', view: 'analytics', icon: '📈' },
      { name: 'Продукты', view: 'products', icon: '📦' },
      { name: 'Партии', view: 'batches', icon: '🌾' },
      { name: 'Производство', view: 'production', icon: '⚙️' },
      { name: 'Черновик', view: 'draft', icon: '🧮' },
      { name: 'Услуги', view: 'services', icon: '🛠️' },
      { name: 'Прочие расходы', view: 'other-expenses', icon: '💸' },
      { name: 'Настройки', view: 'settings', icon: '⚙️' }
    ]
    
    const currentComponent = computed(() => {
      const components = {
        dashboard: 'Dashboard',
        analytics: 'AnalyticsView',
        products: 'ProductsView',
        batches: 'BatchesView',
        production: 'ProductionForm',
        draft: 'DraftCalculator',
        services: 'ServicesView',
        'other-expenses': 'OtherExpensesView',
        settings: 'SettingsView'
      }
      return components[currentView.value] || 'Dashboard'
    })
    
    const toggleSidebar = () => {
      sidebarCollapsed.value = !sidebarCollapsed.value
    }
    
    return {
      currentView,
      menuItems,
      currentComponent,
      sidebarCollapsed,
      toggleSidebar
    }
  }
}
</script>
