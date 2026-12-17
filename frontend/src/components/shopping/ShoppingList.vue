<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { ChevronDown } from '@lucide/vue'
import { useShoppingStore } from '../../stores/shopping'
import { CATEGORIES, CATEGORY_BY_KEY, NO_CATEGORY } from '../../constants/categories'
import AddItemForm from './AddItemForm.vue'
import EditItemDialog from './EditItemDialog.vue'
import ShoppingItemRow from './ShoppingItemRow.vue'
import ErrorBanner from '../ui/ErrorBanner.vue'

// Corpo da lista. O título fica com quem usa:
// a página Compras no celular e a coluna da direita no web.
// Marcado = tenho em casa; desmarcado = falta (comprar).

const store = useShoppingStore()
const { items, missingItems, inStockItems, itemByProduct, loading, loaded, error } = storeToRefs(store)

// --- Preferências de exibição (lembradas no navegador) ---
const VIEW_KEY = 'lifedashboard.shopping.view'
const IN_STOCK_OPEN_KEY = 'lifedashboard.shopping.inStockOpen'

const viewOptions = [
  { value: 'category', label: 'Categorias' },
  { value: 'created', label: 'Data' },
  { value: 'name', label: 'Nome' },
]
const view = ref(localStorage.getItem(VIEW_KEY) ?? 'category')
const inStockOpen = ref(localStorage.getItem(IN_STOCK_OPEN_KEY) !== 'false')
watch(view, (value) => localStorage.setItem(VIEW_KEY, value))
watch(inStockOpen, (value) => localStorage.setItem(IN_STOCK_OPEN_KEY, String(value)))

const byName = (a, b) => a.name.localeCompare(b.name, 'pt-BR')
const byCreated = (a, b) => new Date(a.created_at) - new Date(b.created_at)
const keyOf = (item) => item._key ?? item.id

/** Grupos na ordem dos corredores ("Sem categoria" por último) ou um grupo só, ordenado. */
function arrange(list) {
  if (view.value !== 'category') {
    return [{ key: 'all', label: null, items: [...list].sort(view.value === 'name' ? byName : byCreated) }]
  }
  const buckets = new Map()
  for (const item of list) {
    const key = CATEGORY_BY_KEY[item.category] ? item.category : null
    if (!buckets.has(key)) buckets.set(key, [])
    buckets.get(key).push(item)
  }
  return [...CATEGORIES, NO_CATEGORY]
    .filter((cat) => buckets.has(cat.key))
    .map((cat) => ({ ...cat, key: cat.key ?? 'none', items: buckets.get(cat.key).sort(byName) }))
}

const sections = computed(() => [
  {
    key: 'missing',
    title: 'Faltando',
    count: missingItems.value.length,
    open: true,
    groups: arrange(missingItems.value),
    empty: 'Nada faltando 🎉',
  },
  {
    key: 'in-stock',
    title: 'Em casa',
    count: inStockItems.value.length,
    open: inStockOpen.value,
    groups: arrange(inStockItems.value),
    empty: 'Marque aqui o que você já tem em casa.',
  },
])

// --- Edição (pelo id: o objeto do item é trocado a cada resposta do servidor) ---
const editingId = ref(null)
const editingItem = computed(() => items.value.find((item) => item.id === editingId.value) ?? null)

function rowEvents(item) {
  return {
    toggle: () => store.updateItem(item.id, { in_stock: !item.in_stock }),
    quantity: (quantity) => store.updateItem(item.id, { quantity }),
    edit: () => (editingId.value = item.id),
  }
}

onMounted(store.fetchItems)
</script>

<template>
  <div class="flex flex-col gap-4">
    <AddItemForm :add="store.addItem" :search="store.searchProducts" :listed="itemByProduct" />

    <ErrorBanner v-if="error" :message="error" @dismiss="store.clearError">
      <button
        v-if="!loaded"
        type="button"
        class="cursor-pointer font-medium underline underline-offset-2"
        @click="store.fetchItems"
      >
        Tentar de novo
      </button>
    </ErrorBanner>

    <template v-if="items.length">
      <div class="flex justify-end">
        <div class="inline-flex rounded-lg border border-border bg-bg p-0.5" role="group" aria-label="Exibir por">
          <button
            v-for="opt in viewOptions"
            :key="opt.value"
            type="button"
            :aria-pressed="view === opt.value"
            :class="[
              'cursor-pointer rounded-md px-2.5 py-1 text-xs font-medium transition-colors',
              view === opt.value ? 'bg-card text-text-h shadow-sm' : 'text-text hover:text-text-h',
            ]"
            @click="view = opt.value"
          >
            {{ opt.label }}
          </button>
        </div>
      </div>

      <section
        v-for="section in sections"
        :key="section.key"
        :aria-labelledby="`section-${section.key}`"
        class="flex flex-col gap-2"
        :class="{ 'border-t border-border pt-3': section.key === 'in-stock' }"
      >
        <h3 v-if="section.key === 'missing'" :id="`section-${section.key}`" class="text-sm font-semibold text-text-h">
          {{ section.title }} <span class="font-normal text-text">({{ section.count }})</span>
        </h3>
        <button
          v-else
          :id="`section-${section.key}`"
          type="button"
          :aria-expanded="section.open"
          class="flex cursor-pointer items-center gap-1 text-left text-sm font-semibold text-text-h"
          @click="inStockOpen = !inStockOpen"
        >
          <ChevronDown class="size-4 transition-transform" :class="{ '-rotate-90': !section.open }" aria-hidden="true" />
          {{ section.title }} <span class="font-normal text-text">({{ section.count }})</span>
        </button>

        <template v-if="section.open">
          <p v-if="!section.count" class="py-1 text-sm">{{ section.empty }}</p>
          <div v-for="group in section.groups" :key="group.key">
            <h4
              v-if="group.label"
              class="mt-1 flex items-center gap-1.5 text-xs font-semibold tracking-wide text-text uppercase"
            >
              <span class="text-sm leading-none normal-case">{{ group.emoji }}</span>
              {{ group.label }}
              <span class="font-normal opacity-70">· {{ group.items.length }}</span>
            </h4>
            <TransitionGroup tag="ul" name="list" class="relative divide-y divide-border">
              <ShoppingItemRow
                v-for="item in group.items"
                :key="keyOf(item)"
                :item="item"
                :show-category="view !== 'category'"
                v-on="rowEvents(item)"
              />
            </TransitionGroup>
          </div>
        </template>
      </section>
    </template>

    <p v-else-if="loading" class="py-6 text-center text-sm">Carregando…</p>
    <p v-else-if="loaded" class="py-6 text-center text-sm">
      Nenhum item na lista. Adicione o que você costuma comprar.
    </p>

    <EditItemDialog :item="editingItem" @close="editingId = null" />
  </div>
</template>
