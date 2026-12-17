import { acceptHMRUpdate, defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { shoppingApi } from '../api/shopping'
import { formatQuantity } from '../utils/format'
import { normalizeKey } from '../utils/text'
import { useToastStore } from './toast'

let tempCounter = 0

/**
 * Lista da casa: os itens ficam na lista.
 * Marcado (`in_stock`) = tenho em casa; desmarcado = falta (comprar).
 *
 * Atualizações otimistas: a tela muda na hora e, se a API falhar, a mudança é
 * desfeita e o erro aparece. Itens criados na tela ganham um `_key` local que é
 * mantido quando o servidor responde, para a animação da lista não "piscar".
 */
export const useShoppingStore = defineStore('shopping', () => {
  const toast = useToastStore()

  const items = ref([])
  const loading = ref(false)
  const loaded = ref(false)
  const error = ref('')

  const missingItems = computed(() => items.value.filter((item) => !item.in_stock))
  const inStockItems = computed(() => items.value.filter((item) => item.in_stock))
  const missingCount = computed(() => missingItems.value.length)
  const inStockCount = computed(() => inStockItems.value.length)

  // Para as sugestões mostrarem se o produto já está na lista
  const itemByProduct = computed(() => new Map(items.value.map((item) => [item.product_id, item])))

  // "3 faltando · 12 em casa"
  const summary = computed(() => {
    if (!loaded.value) return ''
    if (!items.value.length) return 'Nada na lista por enquanto.'
    const missing = missingCount.value ? `${missingCount.value} faltando` : 'Nada faltando'
    return `${missing} · ${inStockCount.value} em casa`
  })

  function indexOf(id) {
    return items.value.findIndex((item) => item.id === id)
  }

  function replace(id, value) {
    const index = indexOf(id)
    if (index !== -1) items.value[index] = { ...value, _key: items.value[index]._key }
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

  async function searchProducts(query) {
    try {
      return await shoppingApi.searchProducts(query)
    } catch {
      return []
    }
  }

  /**
   * Coloca um item como "falta". Se ele já está na lista, o servidor só o
   * desmarca (estava em casa) ou soma a quantidade (já faltava).
   * quantity/unit/category omitidos = o servidor decide pelo que o produto lembra.
   */
  async function addItem({ name, quantity = null, unit = null, category = null }) {
    const payload = { name: name.trim() }
    if (quantity != null) payload.quantity = quantity
    if (unit) payload.unit = unit
    if (category) payload.category = category

    // Já está na lista: espera o servidor em vez de mostrar uma linha repetida.
    const key = normalizeKey(payload.name)
    const existing = items.value.find((item) => !item.saving && normalizeKey(item.name) === key)
    const temp = existing ? null : makeTemp(payload)
    if (temp) items.value.push(temp)

    try {
      const saved = await shoppingApi.create(payload)
      // Procura pelo id (e não pela linha temporária): com dois toques rápidos no
      // mesmo produto, as respostas podem chegar fora de ordem.
      if (temp) items.value = items.value.filter((item) => item.id !== temp.id)
      const previous = items.value.find((item) => item.id === saved.id)
      if (previous) {
        replace(saved.id, saved)
        toast.show({
          message: previous.in_stock
            ? `“${saved.name}” estava em casa: agora está faltando.`
            : `“${saved.name}” já estava faltando: agora são ${formatQuantity(saved.quantity, saved.unit)}.`,
        })
      } else {
        items.value.push({ ...saved, _key: temp?._key ?? saved.id })
      }
      return true
    } catch (err) {
      if (temp) items.value = items.value.filter((item) => item.id !== temp.id)
      fail(err)
      return false
    }
  }

  function makeTemp(payload) {
    const now = new Date().toISOString()
    tempCounter += 1
    return {
      id: `tmp-${tempCounter}`,
      _key: `tmp-${tempCounter}`,
      product_id: null,
      name: payload.name,
      quantity: payload.quantity ?? 1,
      unit: payload.unit ?? 'un',
      category: payload.category ?? null,
      in_stock: false,
      created_at: now,
      updated_at: now,
      saving: true, // ainda sem id do servidor: controles ficam desabilitados
    }
  }

  /**
   * Devolve null se deu certo ou a mensagem de erro.
   * silent: não mostra o erro no aviso da lista (quem chamou mostra).
   */
  async function updateItem(id, changes, { silent = false } = {}) {
    const index = indexOf(id)
    if (index === -1) return null
    const previous = items.value[index]
    items.value[index] = { ...previous, ...changes }
    try {
      replace(id, await shoppingApi.update(id, changes))
      return null
    } catch (err) {
      replace(id, previous)
      if (!silent) fail(err)
      return err?.message || 'Algo deu errado.'
    }
  }

  async function removeItem(id) {
    const index = indexOf(id)
    if (index === -1) return
    const [removed] = items.value.splice(index, 1)
    try {
      await shoppingApi.remove(id)
      toast.show({
        message: `“${removed.name}” removido da lista.`,
        actionLabel: 'Desfazer',
        onAction: () => restoreItem(removed, index),
      })
    } catch (err) {
      if (err.status === 404) return // já tinha sido removido
      items.value.splice(Math.min(index, items.value.length), 0, removed)
      fail(err)
    }
  }

  async function restoreItem(removed, index) {
    try {
      const restored = await shoppingApi.restore(removed.id)
      items.value.splice(Math.min(index, items.value.length), 0, { ...restored, _key: removed._key })
    } catch (err) {
      fail(err)
    }
  }

  return {
    items,
    loading,
    loaded,
    error,
    missingItems,
    inStockItems,
    missingCount,
    inStockCount,
    itemByProduct,
    summary,
    fetchItems,
    searchProducts,
    addItem,
    updateItem,
    removeItem,
    clearError,
  }
})

// Em desenvolvimento, troca o store sem recarregar a página quando o arquivo muda
if (import.meta.hot) import.meta.hot.accept(acceptHMRUpdate(useShoppingStore, import.meta.hot))
