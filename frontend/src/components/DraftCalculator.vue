<template>
  <div class="p-6" style="max-width: 1200px; margin: 0 auto;">
    <h2 class="text-3xl font-bold mb-2">🧮 Черновик-калькулятор</h2>
    <p class="text-slate-600 mb-6">Тестовая закупка для расчета рентабельности</p>
    
    <div class="card mb-6">
      <h3 class="text-xl font-bold mb-4">⚙️ Параметры тестовой закупки</h3>
      <div class="grid grid-cols-1 gap-4" style="grid-template-columns: repeat(3, 1fr);">
        <div>
          <label>Тестовый объем (кг)</label>
          <input type="number" :value="draftStore.testKg" @input="updateField('testKg', $event.target.value)">
        </div>
        <div>
          <label>Цена закупа (₸/кг)</label>
          <input type="number" :value="draftStore.purchasePrice" @input="updateField('purchasePrice', $event.target.value)">
        </div>
        <div>
          <label>Услуга (₸/кг)</label>
          <input type="number" :value="draftStore.serviceCost" @input="updateField('serviceCost', $event.target.value)">
        </div>
      </div>
      <div class="bg-blue-50 p-4 rounded-lg mt-4">
        <p class="text-sm text-blue-600">💡 <strong>Себестоимость:</strong> {{ draftStore.purchasePrice + draftStore.serviceCost }} ₸/кг</p>
      </div>
    </div>
    
    <div class="card mb-6">
      <h3 class="text-xl font-bold mb-4">📦 Полученная продукция</h3>
      <div class="space-y-4">
        <div v-for="(product, index) in draftStore.products" :key="index"
             class="p-4 rounded-lg border-2"
             :class="product.constantPrice ? 'border-orange-300 bg-orange-50' : 'border-slate-200'">
          <div class="flex justify-between items-start mb-3">
            <div>
              <h4 class="font-bold text-lg">{{ product.name }}</h4>
              <div class="flex items-center gap-2 mt-1">
                <label class="text-sm text-slate-600">1 мешок =</label>
                <input type="number" :value="product.bagWeight" 
                       @input="updateProduct(index, 'bagWeight', parseInt($event.target.value) || 0)"
                       min="1"
                       class="w-20 px-2 py-1 text-sm border rounded"
                       style="padding: 0.25rem 0.5rem;">
                <span class="text-sm text-slate-600">кг</span>
              </div>
            </div>
            <label class="flex items-center gap-2" style="cursor: pointer;">
              <input type="checkbox" :checked="product.constantPrice"
                     @change="updateProduct(index, 'constantPrice', $event.target.checked)">
              <span class="text-sm" :class="product.constantPrice ? 'text-orange-600 font-medium' : 'text-slate-600'">
                🔒 Константная цена
              </span>
            </label>
          </div>
          <div class="grid gap-3" style="grid-template-columns: repeat(4, 1fr);">
            <div>
              <label class="text-sm font-medium text-slate-600 mb-1">Мешков</label>
              <input type="number" :value="product.bags"
                     @input="updateProduct(index, 'bags', parseInt($event.target.value) || 0)"
                     style="padding: 0.5rem;">
            </div>
            <div>
              <label class="text-sm font-medium text-slate-600 mb-1">Остаток (кг)</label>
              <input type="number" :value="product.remainder"
                     @input="updateProduct(index, 'remainder', parseInt($event.target.value) || 0)"
                     style="padding: 0.5rem;">
            </div>
            <div>
              <label class="text-sm font-medium text-slate-600 mb-1">Цена (₸/кг)</label>
              <input type="number" :value="product.salePrice"
                     @input="updateProduct(index, 'salePrice', parseInt($event.target.value) || 0)"
                     style="padding: 0.5rem;">
            </div>
            <div class="flex items-end">
              <div class="p-3 bg-slate-100 rounded-lg w-full text-center">
                <p class="text-xs text-slate-600">Итого</p>
                <p class="font-bold">{{ product.bags * product.bagWeight + product.remainder }} кг</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="calculations.totalProduced > 0">
      <div class="grid gap-4 mb-6" style="grid-template-columns: repeat(4, 1fr);">
        <div class="bg-gradient-blue rounded-xl shadow-lg p-6 text-white">
          <h3 class="text-sm mb-1" style="opacity: 0.9;">Произведено</h3>
          <p class="text-3xl font-bold">{{ calculations.totalProduced }} кг</p>
          <p class="text-sm" style="opacity: 0.75;">Из {{ draftStore.testKg }} кг</p>
        </div>
        <div class="bg-gradient-orange rounded-xl shadow-lg p-6 text-white">
          <h3 class="text-sm mb-1" style="opacity: 0.9;">Потери</h3>
          <p class="text-3xl font-bold">{{ ((1 - calculations.totalProduced / draftStore.testKg) * 100).toFixed(1) }}%</p>
          <p class="text-sm" style="opacity: 0.75;">{{ draftStore.testKg - calculations.totalProduced }} кг</p>
        </div>
        <div class="bg-gradient-purple rounded-xl shadow-lg p-6 text-white">
          <h3 class="text-sm mb-1" style="opacity: 0.9;">Рентабельность</h3>
          <p class="text-3xl font-bold">{{ calculations.currentProfitability.toFixed(1) }}%</p>
          <p class="text-sm" style="opacity: 0.75;">Текущая</p>
        </div>
        <div class="bg-gradient-green rounded-xl shadow-lg p-6 text-white">
          <h3 class="text-sm mb-1" style="opacity: 0.9;">Прибыль</h3>
          <p class="text-3xl font-bold">{{ (calculations.grossMargin / calculations.totalProduced).toFixed(0) }} ₸/кг</p>
          <p class="text-sm" style="opacity: 0.75;">{{ calculations.grossMargin.toLocaleString() }} ₸</p>
        </div>
      </div>
      
      <div class="card mb-6">
        <h3 class="text-xl font-bold mb-4">📊 Структура производства</h3>
        <div class="space-y-3">
          <div v-for="product in calculations.products" :key="product.name" class="p-4 bg-slate-50 rounded-lg">
            <div class="flex justify-between items-center mb-2">
              <div class="flex-1">
                <p class="font-medium">
                  {{ product.name }}
                  <span v-if="product.constantPrice" class="text-xs px-2 py-1 bg-orange-100 text-orange-700 rounded">🔒</span>
                </p>
                <p class="text-sm text-slate-600">{{ product.kg }} кг ({{ product.percent.toFixed(1) }}%) • {{ product.salePrice }} ₸/кг</p>
              </div>
              <div class="text-right">
                <p class="text-lg font-bold" :class="product.margin > 0 ? 'text-green-600' : 'text-red-600'">
                  {{ product.margin.toLocaleString() }} ₸
                </p>
              </div>
            </div>
            <div class="w-full bg-slate-200 rounded-lg h-2">
              <div class="bg-blue-600 h-2 rounded-lg" :style="{ width: product.percent + '%' }"></div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Прогноз процентов -->
      <div class="card mb-6" style="background: linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%);">
        <div class="flex justify-between items-center mb-4">
          <h3 class="text-xl font-bold">📊 Прогноз процентного распределения</h3>
          <button v-if="!draftStore.forecast" @click="initForecast" class="btn-primary">
            ✨ Начать прогноз
          </button>
        </div>
        
        <div v-if="draftStore.forecast">
          <p class="text-sm text-slate-700 mb-4">
            Из <strong>{{ draftStore.testKg }} кг</strong> сырья:
          </p>
          
          <div class="space-y-4">
            <div v-for="(product, index) in draftStore.forecast.products" :key="index"
                 class="p-4 rounded-lg bg-white border-2"
                 :class="product.constantPrice ? 'border-orange-300' : 'border-blue-200'">
              <div class="flex justify-between items-center mb-2">
                <h4 class="font-bold">
                  {{ product.name }}
                  <span v-if="product.constantPrice" class="text-xs px-2 py-1 bg-orange-100 text-orange-700 rounded ml-2">🔒</span>
                </h4>
                <div class="text-right">
                  <p class="text-sm text-slate-600">
                    Текущий: {{ calculations.products[index]?.percent.toFixed(1) || 0 }}% 
                    ({{ calculations.products[index]?.kg.toLocaleString() || 0 }} кг)
                  </p>
                  <p class="text-sm font-semibold text-blue-600">
                    Прогноз: {{ product.percent.toFixed(1) }}% 
                    ({{ (draftStore.testKg * product.percent / 100).toFixed(0) }} кг / 
                    {{ product.bags }} м + {{ product.remainder.toFixed(1) }} кг)
                  </p>
                </div>
              </div>
              
              <div v-if="!product.constantPrice">
                <input type="range" :value="product.percent"
                       @input="updateForecastPercent(index, parseFloat($event.target.value))"
                       min="0" max="100" step="0.5"
                       class="w-full">
                <div class="flex justify-between text-xs text-slate-600 mt-1">
                  <span>0%</span><span>50%</span><span>100%</span>
                </div>
              </div>
              <div v-else class="text-sm text-orange-600">
                Константная цена - процент не меняется
              </div>
              
              <!-- Изменение -->
              <div v-if="calculations.products[index]" class="mt-2 text-sm">
                <span v-if="(draftStore.testKg * product.percent / 100) > calculations.products[index].kg" 
                      class="text-green-600">
                  ⬆ +{{ ((draftStore.testKg * product.percent / 100) - calculations.products[index].kg).toFixed(0) }} кг
                </span>
                <span v-else-if="(draftStore.testKg * product.percent / 100) < calculations.products[index].kg"
                      class="text-red-600">
                  ⬇ -{{ (calculations.products[index].kg - (draftStore.testKg * product.percent / 100)).toFixed(0) }} кг
                </span>
                <span v-else class="text-slate-500">
                  Без изменений
                </span>
              </div>
            </div>
          </div>
          
          <!-- Потери -->
          <div class="mt-4 p-4 rounded-lg bg-white border-2 border-orange-200">
            <div class="flex justify-between items-center">
              <h4 class="font-bold text-orange-600">⚠️ Потери</h4>
              <p class="text-sm font-semibold text-orange-600">
                {{ draftStore.forecast.lossPercent.toFixed(1) }}% 
                ({{ (draftStore.testKg * draftStore.forecast.lossPercent / 100).toFixed(0) }} кг)
              </p>
            </div>
          </div>
          
          <!-- Кнопки -->
          <div class="flex justify-end gap-3 mt-4">
            <button @click="resetForecast" class="btn-secondary">
              🔄 Сбросить
            </button>
            <button @click="applyForecast" class="btn-primary">
              ✨ Применить прогноз
            </button>
          </div>
        </div>
      </div>
      
      <div class="card" style="background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);">
        <h3 class="text-xl font-bold mb-4">🎯 Калькулятор целевой рентабельности</h3>
        <div class="mb-4">
          <label class="mb-2">
            Целевая рентабельность: <strong class="text-xl text-blue-600">{{ draftStore.targetProfitability }}%</strong>
          </label>
          <input type="range" :value="draftStore.targetProfitability"
                 @input="updateField('targetProfitability', $event.target.value)"
                 min="5" max="100" step="5">
          <div class="flex justify-between text-xs text-slate-600 mt-1">
            <span>5%</span><span>50%</span><span>100%</span>
          </div>
        </div>
        <div class="bg-blue-50 p-4 rounded-lg mb-4">
          <p class="text-blue-600 font-medium">
            💰 Надбавка: <strong class="text-xl">+{{ calculations.priceIncreasePerProduct }} ₸/кг</strong>
            на каждый продукт (из {{ calculations.nonConstantCount }} шт.)
          </p>
        </div>
        <div class="card">
          <h4 class="font-bold mb-3">💰 Новые цены для {{ draftStore.targetProfitability }}%</h4>
          <div class="space-y-2">
            <div v-for="product in calculations.products" :key="product.name"
                 class="flex justify-between items-center p-3 rounded-lg"
                 :class="product.constantPrice ? 'bg-orange-50' : 'bg-blue-50'">
              <div>
                <p class="font-medium">{{ product.name }}</p>
                <p class="text-sm text-slate-600">{{ product.kg }} кг</p>
              </div>
              <div class="text-right">
                <p v-if="product.constantPrice" class="text-sm text-orange-600 font-medium">
                  🔒 {{ product.salePrice }} ₸/кг
                </p>
                <div v-else>
                  <p class="text-lg font-bold text-green-600">
                    {{ product.salePrice }} + {{ product.priceIncrease }} = {{ product.newPrice }} ₸/кг
                  </p>
                  <p class="text-xs text-green-600">+{{ product.priceIncrease }} ₸ к текущей цене</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div v-else class="card text-center" style="padding: 3rem;">
      <p class="text-slate-500 text-lg">👆 Введите данные о полученной продукции</p>
    </div>
  </div>
</template>

<script>
import { useDraftStore } from '../stores/draft'
import { storeToRefs } from 'pinia'

export default {
  name: 'DraftCalculator',
  setup() {
    const draftStore = useDraftStore()
    const { calculations } = storeToRefs(draftStore)
    
    const updateField = (field, value) => {
      draftStore.updateField(field, value)
    }
    
    const updateProduct = (index, field, value) => {
      draftStore.updateProduct(index, field, value)
    }
    
    const initForecast = () => {
      draftStore.initializeForecast()
    }
    
    const updateForecastPercent = (index, newPercent) => {
      draftStore.updateForecastPercent(index, newPercent)
    }
    
    const resetForecast = () => {
      draftStore.resetForecast()
    }
    
    const applyForecast = () => {
      draftStore.applyForecast()
      alert('✅ Прогноз применен! Проверьте новые значения мешков.')
    }
    
    return {
      draftStore,
      calculations,
      updateField,
      updateProduct,
      initForecast,
      updateForecastPercent,
      resetForecast,
      applyForecast
    }
  }
}
</script>
