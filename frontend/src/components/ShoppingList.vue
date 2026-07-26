<script setup>
import { ref, onMounted } from 'vue'

const API_URL = 'http://localhost:8000/api/items'

const items = ref([])
const newItemName = ref('')
const newItemQuantity = ref(1)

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

onMounted(fetchItems)
</script>

<template>
  <div class="shopping-list">
    <h2>Lista de Compras</h2>

    <div class="add-item">
      <input
        v-model="newItemName"
        @keyup.enter="addItem"
        placeholder="Novo item..."
        autofocus
      />
      <input
        v-model.number="newItemQuantity"
        type="number"
        min="1"
        placeholder="1"
      />
      <button @click="addItem">+</button>
    </div>

    <ul v-if="items.length">
      <li v-for="item in items" :key="item.id" :class="{ done: item.done }">
        <input
          type="checkbox"
          :checked="item.done"
          @change="toggleItem(item)"
        />
        <span class="name">{{ item.name }}</span>
        <span class="qty" v-if="item.quantity > 1">x{{ item.quantity }}</span>
        <button class="del" @click="deleteItem(item.id)">&times;</button>
      </li>
    </ul>

    <p v-else class="empty">Nenhum item na lista</p>
  </div>
</template>

<style scoped>
.shopping-list {
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 20px;
  min-width: 260px;
}

h2 {
  font-size: 18px;
  margin: 0 0 14px;
  color: var(--text-h);
}

.add-item {
  display: flex;
  gap: 6px;
  margin-bottom: 16px;
}

.add-item input[type="text"] {
  flex: 1;
  padding: 6px 10px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--bg);
  color: var(--text);
  font-size: 14px;
}

.add-item input[type="number"] {
  width: 48px;
  padding: 6px 4px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--bg);
  color: var(--text);
  font-size: 14px;
  text-align: center;
}

.add-item button {
  padding: 6px 12px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
}

ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

li {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0;
  border-bottom: 1px solid var(--border);
}

li:last-child {
  border-bottom: none;
}

li.done .name {
  text-decoration: line-through;
  opacity: 0.5;
}

.name {
  flex: 1;
  font-size: 15px;
  color: var(--text);
}

.qty {
  font-size: 13px;
  color: var(--accent);
  background: var(--accent-bg);
  padding: 2px 6px;
  border-radius: 4px;
}

.del {
  background: none;
  border: none;
  color: var(--text);
  font-size: 16px;
  cursor: pointer;
  opacity: 0.4;
  padding: 0 4px;
}

.del:hover {
  opacity: 1;
  color: #e53e3e;
}

input[type="checkbox"] {
  accent-color: var(--accent);
  cursor: pointer;
}

.empty {
  text-align: center;
  color: var(--text);
  opacity: 0.5;
  font-size: 14px;
  margin: 12px 0;
}
</style>
