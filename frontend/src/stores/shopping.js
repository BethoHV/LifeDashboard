import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { shoppingApi } from '../api/shopping'

let tempCounter = 0

/**
 * Estado da lista de compras com atualizações otimistas:
 * a tela muda na hora e, se a API falhar, a mudança é desfeita e o erro aparece.
 */
export const useShoppingStore = defineStore('shopping', () => {
  const items = ref([])
  const loading = ref(false)
  const loaded = ref(false)
  const error = ref('')

  const pendingCount = computed(() => items.value.filter((item) => !item.done).length)
  const doneCount = computed(() => items.value.length - pendingCount.value)

  // Texto curto do tipo "2 de 5 comprados · 3 pendentes"
  const summary = computed(() => {
    if (!loaded.value) return ''
    if (!items.value.length) return 'Nada na lista por enquanto.'
    const pending = pendingCount.value
    return `${doneCount.value} de ${items.value.length} comprados · ${pending} ${pending === 1 ? 'pendente' : 'pendentes'}`
  })

  function indexOf(id) {
    return items.value.findIndex((item) => item.id === id)
  }

  function replace(id, value) {
    const index = indexOf(id)
    if (index !== -1) items.value[index] = value
  }

  function fail(err) {
    error.value = err?.message || 'Algo deu errado.'
  }

  function clearError() {
    error.value = ''
  }

  async function fetchItems() {
    loading.value = true
    try {
      items.value = await shoppingApi.list()
      loaded.value = true
      error.value = ''
    } catch (err) {
      fail(err)
    } finally {
      loading.value = false
    }
  }

  async function addItem({ name, quantity = 1, category = null }) {
    const now = new Date().toISOString()
    const temp = {
      id: `tmp-${++tempCounter}`,
      name: name.trim(),
      quantity,
      category,
      done: false,
      created_at: now,
      updated_at: now,
      saving: true, // ainda sem id do servidor: controles ficam desabilitados
    }
    items.value.push(temp)
    try {
      replace(temp.id, await shoppingApi.create({ name: temp.name, quantity, category }))
      return true
    } catch (err) {
      items.value = items.value.filter((item) => item.id !== temp.id)
      fail(err)
      return false
    }
  }

  async function updateItem(id, changes) {
    const index = indexOf(id)
    if (index === -1) return
    const previous = items.value[index]
    items.value[index] = { ...previous, ...changes }
    try {
      replace(id, await shoppingApi.update(id, changes))
    } catch (err) {
      replace(id, previous)
      fail(err)
    }
  }

  async function removeItem(id) {
    const index = indexOf(id)
    if (index === -1) return
    const [removed] = items.value.splice(index, 1)
    try {
      await shoppingApi.remove(id)
    } catch (err) {
      if (err.status === 404) return // já tinha sido removido
      items.value.splice(Math.min(index, items.value.length), 0, removed)
      fail(err)
    }
  }

  return {
    items,
    loading,
    loaded,
    error,
    pendingCount,
    doneCount,
    summary,
    fetchItems,
    addItem,
    updateItem,
    removeItem,
    clearError,
  }
})
