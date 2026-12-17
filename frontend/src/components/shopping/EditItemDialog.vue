<script setup>
import { computed, nextTick, ref, watch } from 'vue'
import { Trash2, X } from '@lucide/vue'
import { CATEGORIES } from '../../constants/categories'
import { UNITS } from '../../constants/units'
import { useShoppingStore } from '../../stores/shopping'

// Editar nome, categoria e unidade de um item. Também é onde se remove o item.
const props = defineProps({
  item: { type: Object, default: null },
})
const emit = defineEmits(['close'])

const store = useShoppingStore()
const dialog = ref(null)
const nameInput = ref(null)
const name = ref('')
const category = ref('')
const unit = ref('un')
const saving = ref(false)
const errorText = ref('')

const cleanName = computed(() => name.value.trim().replace(/\s+/g, ' '))

// Abre quando recebe um item e fecha quando ele some (ex.: removido)
watch(
  () => props.item?.id,
  async (id) => {
    if (!id) {
      dialog.value?.close()
      return
    }
    name.value = props.item.name
    category.value = props.item.category ?? ''
    unit.value = props.item.unit
    errorText.value = ''
    saving.value = false
    await nextTick()
    if (!dialog.value.open) dialog.value.showModal()
    nameInput.value?.focus()
  },
)

function close() {
  dialog.value?.close() // dispara @close
}

function onBackdropClick(event) {
  // O formulário ocupa o diálogo todo: um clique no próprio <dialog> é no fundo escurecido.
  if (event.target === dialog.value) close()
}

async function save() {
  if (!cleanName.value || saving.value) return
  const changes = {}
  if (cleanName.value !== props.item.name) changes.name = cleanName.value
  if ((category.value || null) !== props.item.category) changes.category = category.value || null
  if (unit.value !== props.item.unit) changes.unit = unit.value
  if (!Object.keys(changes).length) {
    close()
    return
  }

  saving.value = true
  errorText.value = ''
  const message = await store.updateItem(props.item.id, changes, { silent: true })
  saving.value = false
  if (message) errorText.value = message
  else close()
}

function remove() {
  const id = props.item.id
  close()
  store.removeItem(id)
}
</script>

<template>
  <dialog
    ref="dialog"
    aria-labelledby="edit-item-title"
    class="m-auto w-[min(26rem,calc(100%-2rem))] rounded-2xl border border-border bg-card p-0 text-text shadow-xl backdrop:bg-black/50"
    @close="emit('close')"
    @click="onBackdropClick"
  >
    <form v-if="item" class="flex flex-col gap-4 p-5" @submit.prevent="save">
      <header class="flex items-center justify-between">
        <h2 id="edit-item-title" class="text-lg font-semibold text-text-h">Editar item</h2>
        <button
          type="button"
          aria-label="Fechar"
          class="grid size-8 cursor-pointer place-items-center rounded-lg hover:bg-bg hover:text-text-h"
          @click="close"
        >
          <X class="size-4" aria-hidden="true" />
        </button>
      </header>

      <label class="flex flex-col gap-1.5 text-sm">
        Nome
        <input
          ref="nameInput"
          v-model="name"
          maxlength="100"
          required
          autocomplete="off"
          class="h-11 rounded-lg border border-border bg-bg px-3 text-[15px] text-text-h outline-none focus:border-accent focus:ring-2 focus:ring-accent-bg"
        />
      </label>

      <div class="flex gap-3">
        <label class="flex min-w-0 flex-1 flex-col gap-1.5 text-sm">
          Categoria
          <select
            v-model="category"
            class="h-11 cursor-pointer rounded-lg border border-border bg-bg px-2 text-[15px] text-text-h outline-none focus:border-accent focus:ring-2 focus:ring-accent-bg"
          >
            <option value="">🏷️ Sem categoria</option>
            <option v-for="cat in CATEGORIES" :key="cat.key" :value="cat.key">{{ cat.emoji }} {{ cat.label }}</option>
          </select>
        </label>

        <label class="flex w-24 flex-col gap-1.5 text-sm">
          Unidade
          <select
            v-model="unit"
            class="h-11 cursor-pointer rounded-lg border border-border bg-bg px-2 text-[15px] text-text-h outline-none focus:border-accent focus:ring-2 focus:ring-accent-bg"
          >
            <option v-for="u in UNITS" :key="u.key" :value="u.key">{{ u.label }}</option>
          </select>
        </label>
      </div>

      <p class="text-xs">A categoria e a unidade ficam lembradas para a próxima vez.</p>

      <p v-if="errorText" role="alert" class="rounded-lg bg-danger-bg px-3 py-2 text-sm text-danger">
        {{ errorText }}
      </p>

      <footer class="flex items-center gap-2 pt-1">
        <button
          type="button"
          class="mr-auto inline-flex h-10 cursor-pointer items-center gap-1.5 rounded-lg px-3 text-sm font-medium text-danger hover:bg-danger-bg"
          @click="remove"
        >
          <Trash2 class="size-4" aria-hidden="true" />
          Remover
        </button>
        <button
          type="button"
          class="h-10 cursor-pointer rounded-lg px-4 text-sm font-medium hover:bg-bg hover:text-text-h"
          @click="close"
        >
          Cancelar
        </button>
        <button
          type="submit"
          :disabled="!cleanName || saving"
          class="h-10 cursor-pointer rounded-lg bg-accent px-4 text-sm font-semibold text-on-accent hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Salvar
        </button>
      </footer>
    </form>
  </dialog>
</template>
