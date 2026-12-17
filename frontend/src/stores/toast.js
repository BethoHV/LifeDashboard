import { acceptHMRUpdate, defineStore } from 'pinia'
import { ref } from 'vue'

let timer = null

/** Uma mensagem curta por vez, com botão de ação opcional (ex.: "Desfazer"). */
export const useToastStore = defineStore('toast', () => {
  const toast = ref(null)

  function show({ message, actionLabel = null, onAction = null, timeout = 5000 }) {
    clearTimeout(timer)
    toast.value = { id: Date.now(), message, actionLabel, onAction }
    timer = setTimeout(dismiss, timeout)
  }

  function dismiss() {
    clearTimeout(timer)
    toast.value = null
  }

  function runAction() {
    const action = toast.value?.onAction
    dismiss()
    action?.()
  }

  return { toast, show, dismiss, runAction }
})

if (import.meta.hot) import.meta.hot.accept(acceptHMRUpdate(useToastStore, import.meta.hot))
