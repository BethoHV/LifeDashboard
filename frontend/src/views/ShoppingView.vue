<script setup>
import { computed, onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useShoppingStore } from '../stores/shopping'
import AddItemForm from '../components/shopping/AddItemForm.vue'
import ShoppingItemRow from '../components/shopping/ShoppingItemRow.vue'
import ErrorBanner from '../components/ui/ErrorBanner.vue'

const store = useShoppingStore()
const { items, loading, loaded, error, pendingCount, doneCount } = storeToRefs(store)

const sortOptions = [
  { value: 'created', label: 'Data' },
  { value: 'name', label: 'Nome' },
  { value: 'done', label: 'Marcados' },
]
const sortBy = ref('created')
const sortDir = ref('asc')

function setSort(value) {
  if (sortBy.value === value) {
    sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortBy.value = value
    sortDir.value = 'asc'
  }
}

const sortedItems = computed(() => {
  const dir = sortDir.value === 'asc' ? 1 : -1
  const byCreated = (a, b) => new Date(a.created_at) - new Date(b.created_at)
  const compare = {
    created: byCreated,
    name: (a, b) => a.name.localeCompare(b.name, 'pt-BR'),
    done: (a, b) => Number(a.done) - Number(b.done) || byCreated(a, b),
  }[sortBy.value]
  return [...items.value].sort((a, b) => compare(a, b) * dir)
})

const summary = computed(() => {
  if (!loaded.value) return ''
  if (!items.value.length) return 'Nada na lista por enquanto.'
  const pending = pendingCount.value
  return `${doneCount.value} de ${items.value.length} comprados · ${pending} ${pending === 1 ? 'pendente' : 'pendentes'}`
})

onMounted(store.fetchItems)
</script>

<template>
  <section class="mx-auto w-full max-w-2xl">
    <header class="mb-5">
      <h1 class="text-2xl font-semibold text-text-h">Lista de compras</h1>
      <p v-if="summary" class="mt-1 text-sm">{{ summary }}</p>
    </header>

    <div class="flex flex-col gap-4 rounded-xl border border-border bg-card p-4">
      <AddItemForm :add="store.addItem" />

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

      <div
        v-if="items.length > 1"
        class="inline-flex self-start rounded-lg border border-border bg-bg p-0.5"
        role="group"
        aria-label="Ordenar por"
      >
        <button
          v-for="opt in sortOptions"
          :key="opt.value"
          type="button"
          :aria-pressed="sortBy === opt.value"
          :class="[
            'cursor-pointer rounded-md px-3 py-1 text-xs font-medium transition-colors',
            sortBy === opt.value ? 'bg-card text-text-h shadow-sm' : 'text-text hover:text-text-h',
          ]"
          @click="setSort(opt.value)"
        >
          {{ opt.label }}
          <span v-if="sortBy === opt.value" class="ml-0.5 text-[10px]">
            {{ sortDir === 'asc' ? '▲' : '▼' }}
          </span>
        </button>
      </div>

      <ul v-if="items.length" class="divide-y divide-border">
        <ShoppingItemRow
          v-for="item in sortedItems"
          :key="item.id"
          :item="item"
          @toggle="store.updateItem(item.id, { done: !item.done })"
          @quantity="(quantity) => store.updateItem(item.id, { quantity })"
          @remove="store.removeItem(item.id)"
        />
      </ul>

      <p v-else-if="loading" class="py-6 text-center text-sm">Carregando…</p>
      <p v-else-if="loaded" class="py-6 text-center text-sm">
        Nenhum item na lista. Adicione o primeiro acima.
      </p>
    </div>
  </section>
</template>
