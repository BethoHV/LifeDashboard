<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { ChevronDown, Plus } from '@lucide/vue'
import { CATEGORIES, CATEGORY_BY_KEY } from '../../constants/categories'

const props = defineProps({
  // Função assíncrona que salva o item e devolve true/false
  add: { type: Function, required: true },
})

const name = ref('')
const quantity = ref(1)
const category = ref(null)
const menuOpen = ref(false)
const menuRef = ref(null)
const nameInput = ref(null)

const selected = computed(() => CATEGORY_BY_KEY[category.value] ?? null)
const canSubmit = computed(() => name.value.trim().length > 0)

function clampQuantity(value) {
  const n = Math.trunc(Number(value))
  return Number.isFinite(n) ? Math.min(Math.max(n, 1), 999) : 1
}

function choose(key) {
  category.value = key
  menuOpen.value = false
  nameInput.value?.focus()
}

async function submit() {
  if (!canSubmit.value) return
  const data = {
    name: name.value.trim(),
    quantity: clampQuantity(quantity.value),
    category: category.value,
  }
  // Limpa na hora (o item aparece otimista na lista). A categoria fica
  // selecionada para adicionar vários itens do mesmo tipo.
  name.value = ''
  quantity.value = 1
  nameInput.value?.focus()

  const ok = await props.add(data)
  if (!ok && !name.value) {
    // Falhou: devolve o texto para a pessoa não ter que digitar de novo.
    name.value = data.name
    quantity.value = data.quantity
  }
}

function onDocumentClick(event) {
  if (menuRef.value && !menuRef.value.contains(event.target)) menuOpen.value = false
}

onMounted(() => document.addEventListener('click', onDocumentClick))
onBeforeUnmount(() => document.removeEventListener('click', onDocumentClick))
</script>

<template>
  <form class="flex items-stretch gap-2" @submit.prevent="submit">
    <div ref="menuRef" class="relative" @keydown.esc="menuOpen = false">
      <button
        type="button"
        :aria-expanded="menuOpen"
        aria-haspopup="true"
        :aria-label="`Categoria: ${selected?.label ?? 'nenhuma'}`"
        :title="selected?.label ?? 'Categoria'"
        class="inline-flex h-11 items-center gap-1 rounded-lg border border-border bg-bg px-2.5 text-text hover:text-text-h focus-visible:outline-2 focus-visible:outline-accent"
        @click="menuOpen = !menuOpen"
      >
        <span class="text-base leading-none">{{ selected?.emoji ?? '🏷️' }}</span>
        <ChevronDown class="size-4" aria-hidden="true" />
      </button>

      <div
        v-if="menuOpen"
        class="absolute z-20 mt-1 w-44 rounded-lg border border-border bg-card p-1 shadow-lg"
      >
        <button
          type="button"
          :class="[
            'flex w-full items-center gap-2 rounded-md px-2 py-2 text-left text-sm hover:bg-bg hover:text-text-h',
            category === null ? 'text-text-h' : 'text-text',
          ]"
          @click="choose(null)"
        >
          <span class="text-base">🏷️</span> Sem categoria
        </button>
        <button
          v-for="cat in CATEGORIES"
          :key="cat.key"
          type="button"
          :class="[
            'flex w-full items-center gap-2 rounded-md px-2 py-2 text-left text-sm hover:bg-bg hover:text-text-h',
            category === cat.key ? 'bg-accent-bg text-accent' : 'text-text',
          ]"
          @click="choose(cat.key)"
        >
          <span class="text-base">{{ cat.emoji }}</span> {{ cat.label }}
        </button>
      </div>
    </div>

    <input
      ref="nameInput"
      v-model="name"
      placeholder="Novo item..."
      maxlength="100"
      aria-label="Nome do item"
      autocomplete="off"
      class="h-11 min-w-0 flex-1 rounded-lg border border-border bg-bg px-3 text-[15px] text-text-h outline-none placeholder:text-text focus:border-accent focus:ring-2 focus:ring-accent-bg"
    />

    <input
      v-model="quantity"
      type="number"
      min="1"
      max="999"
      inputmode="numeric"
      aria-label="Quantidade"
      class="h-11 w-16 rounded-lg border border-border bg-bg px-2 text-center text-[15px] text-text-h outline-none focus:border-accent focus:ring-2 focus:ring-accent-bg"
      @blur="quantity = clampQuantity(quantity)"
    />

    <button
      type="submit"
      :disabled="!canSubmit"
      aria-label="Adicionar item"
      class="grid h-11 w-11 shrink-0 cursor-pointer place-items-center rounded-lg bg-accent text-on-accent transition hover:brightness-110 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:cursor-not-allowed disabled:opacity-40"
    >
      <Plus class="size-5" aria-hidden="true" />
    </button>
  </form>
</template>
