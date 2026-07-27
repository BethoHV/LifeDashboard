<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'

const API_URL = 'http://localhost:8000/api/items'

const items = ref([])
const newItemName = ref('')
const newItemQuantity = ref(1)
const sortBy = ref('created')
const sortDir = ref('asc')

const showCategoryDropdown = ref(false)
const selectedCategory = ref('')
const categoryRef = ref(null)

const categories = [
  { emoji: '🍎', label: 'Alimentos' },
  { emoji: '🧼', label: 'Limpeza' },
  { emoji: '🧴', label: 'Higiene' },
  { emoji: '🥤', label: 'Bebidas' },
  { emoji: '📦', label: 'Outros' },
]

function setSort(value) {
  if (sortBy.value === value) {
    sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortBy.value = value
    sortDir.value = 'asc'
  }
}

const sortedItems = computed(() => {
  const list = [...items.value]
  const dir = sortDir.value === 'asc' ? 1 : -1
  switch (sortBy.value) {
    case 'name':
      return list.sort((a, b) => a.name.localeCompare(b.name) * dir)
    case 'done':
      return list.sort((a, b) => (Number(a.done) - Number(b.done)) * dir)
    default:
      return list.sort((a, b) => (new Date(a.created_at).getTime() - new Date(b.created_at).getTime()) * dir)
  }
})

const sortOptions = [
  { value: 'created', label: 'Data' },
  { value: 'name', label: 'Nome' },
  { value: 'done', label: 'Marcados' },
]

function selectCategory(cat) {
  selectedCategory.value = cat.emoji
  showCategoryDropdown.value = false
}

function handleClickOutside(e) {
  if (categoryRef.value && !categoryRef.value.contains(e.target)) {
    showCategoryDropdown.value = false
  }
}

onMounted(() => {
  fetchItems()
  document.addEventListener('click', handleClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})

async function fetchItems() {
  const res = await fetch(API_URL)
  items.value = await res.json()
}

async function addItem() {
  if (!newItemName.value.trim()) return
  await fetch(API_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      name: newItemName.value.trim(),
      quantity: newItemQuantity.value,
    }),
  })
  newItemName.value = ''
  newItemQuantity.value = 1
  await fetchItems()
}

async function toggleItem(item) {
  await fetch(`${API_URL}/${item.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ done: !item.done }),
  })
  await fetchItems()
}

async function deleteItem(id) {
  await fetch(`${API_URL}/${id}`, { method: 'DELETE' })
  await fetchItems()
}
</script>

<template>
  <div class="bg-card border border-border rounded-[10px] p-2 min-w-[260px]">
    <h2 class="text-lg font-semibold text-text-h mb-3.5">Lista de Compras</h2>

    <div class="flex items-stretch rounded-[10px] shadow-sm mb-4" ref="categoryRef">
      <div class="relative">
        <button
          @click.stop="showCategoryDropdown = !showCategoryDropdown"
          type="button"
          class="inline-flex items-center shrink-0 text-text bg-bg border border-border hover:bg-card hover:text-text-h font-medium rounded-s-[10px] text-sm leading-5 px-3 py-2.5 focus:outline-none focus:border-accent"
        >
          <span class="text-sm leading-5 me-1.5">{{ selectedCategory || '🏷️' }}</span>
          <svg class="w-4 h-4" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" width="24" height="24" fill="none" viewBox="0 0 24 24"><path stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m19 9-7 7-7-7"/></svg>
        </button>
        <div
          v-if="showCategoryDropdown"
          class="absolute z-20 bg-card border border-border rounded-lg shadow-lg w-36 mt-1"
        >
          <ul class="p-1.5 text-sm text-text font-medium">
            <li v-for="cat in categories" :key="cat.label">
              <a
                href="#"
                @click.prevent="selectCategory(cat)"
                class="flex items-center gap-2 p-2 hover:bg-bg hover:text-text-h rounded-md"
              >
                <span class="text-base">{{ cat.emoji }}</span>
                <span>{{ cat.label }}</span>
              </a>
            </li>
          </ul>
        </div>
      </div>

      <input
        v-model="newItemName"
        @keyup.enter="addItem"
        placeholder="Novo item..."
        autofocus
        class="-ms-px px-3 py-2.5 bg-bg border border-border text-text-h text-sm leading-5 focus:ring-2 focus:ring-[var(--color-accent-bg)] focus:border-accent focus:z-10 block w-full placeholder:text-text outline-none"
      />

      <button
        @click="addItem"
        type="button"
        class="-ms-px inline-flex items-center justify-center shrink-0 text-white bg-accent hover:brightness-110 border border-accent shadow-sm font-medium rounded-e-[10px] text-sm px-2.5 py-2.5 focus:outline-none cursor-pointer"
      >
        <svg class="w-4 h-4" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" width="24" height="24" fill="none" viewBox="0 0 24 24"><path stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 5v14m-7-7h14"/></svg>
      </button>
    </div>

    <div class="flex gap-1 mb-3">
      <button
        v-for="opt in sortOptions"
        :key="opt.value"
        :class="[
          'flex-1 px-2 py-1 border border-border rounded-md bg-bg text-text text-xs cursor-pointer transition-opacity opacity-60',
          sortBy === opt.value ? 'opacity-100 bg-accent text-white border-accent' : 'hover:opacity-90'
        ]"
        @click="setSort(opt.value)"
      >
        {{ opt.label }}
        <span v-if="sortBy === opt.value" class="ml-1 text-[10px]">{{ sortDir === 'asc' ? '▲' : '▼' }}</span>
      </button>
    </div>

    <ul v-if="items.length" class="list-none p-0 m-0">
      <li
        v-for="item in sortedItems"
        :key="item.id"
        class="flex items-center gap-2 py-2 border-b border-border last:border-b-0"
      >
        <input
          type="checkbox"
          :checked="item.done"
          @change="toggleItem(item)"
          class="accent-accent cursor-pointer"
        />
        <span class="flex-1 text-[15px] text-text" :class="{ 'line-through opacity-50': item.done }">{{ item.name }}</span>
        <span v-if="item.quantity > 1" class="text-xs text-accent bg-accent-bg px-1.5 py-0.5 rounded">{{ item.quantity }}</span>
        <button
          @click="deleteItem(item.id)"
          class="bg-transparent border-none text-text text-base cursor-pointer opacity-40 px-1 hover:opacity-100 hover:text-red-500"
        >&times;</button>
      </li>
    </ul>

    <p v-else class="text-center text-text opacity-50 text-sm my-3">Nenhum item na lista</p>
  </div>
</template>
