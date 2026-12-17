<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { ChevronDown, Plus } from '@lucide/vue'
import { CATEGORIES, CATEGORY_BY_KEY } from '../../constants/categories'
import { UNITS, UNIT_BY_KEY } from '../../constants/units'
import { parseItemText } from '../../utils/parseItem'
import { formatQuantity, toQuantity } from '../../utils/format'

const props = defineProps({
  // async (data) => boolean: salva o item
  add: { type: Function, required: true },
  // async (texto) => produtos: sugestões para o nome
  search: { type: Function, required: true },
  // product_id -> item da lista, para a sugestão dizer se está em casa ou faltando
  listed: { type: Map, default: () => new Map() },
})

const name = ref('')
const quantity = ref('1')
const unit = ref('un')
const unitTouched = ref(false)
// Quantidade só é enviada se foi digitada; senão o item mantém a de sempre
const quantityTouched = ref(false)
// null = automática: o servidor usa a categoria que o produto já tem
const category = ref(null)
const menuOpen = ref(false)
const menuRef = ref(null)
const nameInput = ref(null)

const suggestions = ref([])
const suggestionsOpen = ref(false)
const highlighted = ref(-1)
let searchSeq = 0
let searchTimer = null

const parsed = computed(() => parseItemText(name.value))
const selected = computed(() => CATEGORY_BY_KEY[category.value] ?? null)
const canSubmit = computed(() => parsed.value.name.length > 0)
const showSuggestions = computed(() => suggestionsOpen.value && suggestions.value.length > 0)

// Mostra como "2kg arroz" foi entendido
const parsedHint = computed(() => {
  const { quantity: q, unit: u, name: n } = parsed.value
  if (!q) return ''
  return `${formatQuantity(q, u ?? (unitTouched.value ? unit.value : 'un'))} · ${n}`
})

watch(
  () => parsed.value.name,
  (text) => {
    clearTimeout(searchTimer)
    highlighted.value = -1
    if (text.length < 2) {
      suggestions.value = []
      return
    }
    searchTimer = setTimeout(async () => {
      const seq = ++searchSeq
      const result = await props.search(text)
      if (seq === searchSeq) suggestions.value = result // ignora respostas atrasadas
    }, 150)
  },
)

function chooseCategory(key) {
  category.value = key
  menuOpen.value = false
  nameInput.value?.focus()
}

function submit() {
  if (highlighted.value >= 0 && showSuggestions.value) {
    pick(suggestions.value[highlighted.value])
    return
  }
  if (canSubmit.value) send(parsed.value.name)
}

// Escolher uma sugestão já adiciona o item
function pick(product) {
  send(product.name)
}

// Sem unidade/categoria escolhidas, o servidor usa o que o produto lembra.
async function send(itemName) {
  const data = {
    name: itemName,
    quantity: parsed.value.quantity ?? (quantityTouched.value ? toQuantity(quantity.value) : null),
    unit: parsed.value.unit ?? (unitTouched.value ? unit.value : null),
    category: category.value,
  }
  const typed = {
    name: name.value,
    quantity: quantity.value,
    unit: unit.value,
    unitTouched: unitTouched.value,
    quantityTouched: quantityTouched.value,
  }
  name.value = ''
  quantity.value = '1'
  unit.value = 'un'
  unitTouched.value = false
  quantityTouched.value = false
  category.value = null
  suggestions.value = []
  suggestionsOpen.value = false
  nameInput.value?.focus()

  const ok = await props.add(data)
  if (!ok && !name.value) {
    // Falhou: devolve o que foi digitado para não ter que digitar de novo.
    name.value = typed.name
    quantity.value = typed.quantity
    unit.value = typed.unit
    unitTouched.value = typed.unitTouched
    quantityTouched.value = typed.quantityTouched
  }
}

function onNameKeydown(event) {
  const total = suggestions.value.length
  if (event.key === 'ArrowDown' && total) {
    event.preventDefault()
    suggestionsOpen.value = true
    highlighted.value = (highlighted.value + 1) % total
  } else if (event.key === 'ArrowUp' && total) {
    event.preventDefault()
    highlighted.value = highlighted.value <= 0 ? total - 1 : highlighted.value - 1
  } else if (event.key === 'Escape') {
    suggestionsOpen.value = false
    highlighted.value = -1
  }
}

function onDocumentClick(event) {
  if (menuRef.value && !menuRef.value.contains(event.target)) menuOpen.value = false
}

onMounted(() => document.addEventListener('click', onDocumentClick))
onBeforeUnmount(() => {
  document.removeEventListener('click', onDocumentClick)
  clearTimeout(searchTimer)
})
</script>

<template>
  <form class="flex flex-col gap-2" @submit.prevent="submit">
    <!-- Linha 1: nome (aceita "2kg arroz") + adicionar -->
    <div class="relative flex gap-2">
      <input
        ref="nameInput"
        v-model="name"
        placeholder="O que falta? Ex.: 2kg arroz"
        maxlength="100"
        aria-label="Nome do item"
        autocomplete="off"
        role="combobox"
        aria-autocomplete="list"
        aria-controls="item-suggestions"
        :aria-expanded="showSuggestions"
        :aria-activedescendant="highlighted >= 0 ? `suggestion-${highlighted}` : undefined"
        class="h-11 min-w-0 flex-1 rounded-lg border border-border bg-bg px-3 text-[15px] text-text-h outline-none placeholder:text-text focus:border-accent focus:ring-2 focus:ring-accent-bg"
        @input="suggestionsOpen = true"
        @focus="suggestionsOpen = true"
        @blur="suggestionsOpen = false"
        @keydown="onNameKeydown"
      />
      <button
        type="submit"
        :disabled="!canSubmit"
        aria-label="Adicionar item"
        class="grid h-11 w-11 shrink-0 cursor-pointer place-items-center rounded-lg bg-accent text-on-accent transition hover:brightness-110 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:cursor-not-allowed disabled:opacity-40"
      >
        <Plus class="size-5" aria-hidden="true" />
      </button>

      <ul
        v-if="showSuggestions"
        id="item-suggestions"
        role="listbox"
        aria-label="Sugestões"
        class="absolute inset-x-0 top-12 z-30 overflow-hidden rounded-lg border border-border bg-card p-1 shadow-lg"
      >
        <li
          v-for="(product, index) in suggestions"
          :id="`suggestion-${index}`"
          :key="product.id"
          role="option"
          :aria-selected="index === highlighted"
          :class="[
            'flex cursor-pointer items-center gap-2 rounded-md px-2 py-2 text-sm',
            index === highlighted ? 'bg-accent-bg text-text-h' : 'text-text hover:bg-bg hover:text-text-h',
          ]"
          @mousedown.prevent="pick(product)"
        >
          <span class="text-base leading-none">{{ CATEGORY_BY_KEY[product.category]?.emoji ?? '🏷️' }}</span>
          <span class="flex-1 truncate">{{ product.name }}</span>
          <span v-if="product.unit !== 'un'" class="text-xs">{{ UNIT_BY_KEY[product.unit]?.label }}</span>
          <span
            v-if="listed.has(product.id)"
            :class="['text-xs', listed.get(product.id).in_stock ? 'opacity-70' : 'font-medium text-accent']"
          >
            {{ listed.get(product.id).in_stock ? 'em casa' : 'faltando' }}
          </span>
        </li>
      </ul>
    </div>

    <!-- Linha 2: categoria, quantidade e unidade (opcionais) -->
    <div class="flex gap-2">
      <div ref="menuRef" class="relative min-w-0 flex-1" @keydown.esc="menuOpen = false">
        <button
          type="button"
          :aria-expanded="menuOpen"
          aria-haspopup="true"
          :aria-label="`Categoria: ${selected?.label ?? 'automática'}`"
          class="inline-flex h-9 w-full items-center gap-2 rounded-lg border border-border bg-bg px-2.5 text-sm text-text hover:text-text-h focus-visible:outline-2 focus-visible:outline-accent"
          @click="menuOpen = !menuOpen"
        >
          <span class="text-base leading-none">{{ selected?.emoji ?? '🏷️' }}</span>
          <span class="flex-1 truncate text-left">{{ selected?.label ?? 'Categoria' }}</span>
          <ChevronDown class="size-4 shrink-0" aria-hidden="true" />
        </button>

        <div
          v-if="menuOpen"
          class="absolute z-20 mt-1 max-h-72 w-56 overflow-y-auto rounded-lg border border-border bg-card p-1 shadow-lg"
        >
          <button
            type="button"
            :class="[
              'flex w-full items-center gap-2 rounded-md px-2 py-2 text-left text-sm hover:bg-bg hover:text-text-h',
              category === null ? 'bg-accent-bg text-accent' : 'text-text',
            ]"
            @click="chooseCategory(null)"
          >
            <span class="text-base">🏷️</span>
            <span>Automática <span class="opacity-70">(lembra a última)</span></span>
          </button>
          <button
            v-for="cat in CATEGORIES"
            :key="cat.key"
            type="button"
            :class="[
              'flex w-full items-center gap-2 rounded-md px-2 py-2 text-left text-sm hover:bg-bg hover:text-text-h',
              category === cat.key ? 'bg-accent-bg text-accent' : 'text-text',
            ]"
            @click="chooseCategory(cat.key)"
          >
            <span class="text-base">{{ cat.emoji }}</span> {{ cat.label }}
          </button>
        </div>
      </div>

      <input
        v-model="quantity"
        inputmode="decimal"
        aria-label="Quantidade"
        class="h-9 w-14 rounded-lg border border-border bg-bg px-2 text-center text-sm text-text-h outline-none focus:border-accent focus:ring-2 focus:ring-accent-bg"
        @input="quantityTouched = true"
        @blur="quantity = String(toQuantity(quantity) ?? 1).replace('.', ',')"
      />

      <select
        v-model="unit"
        aria-label="Unidade"
        class="h-9 w-20 cursor-pointer rounded-lg border border-border bg-bg px-2 text-sm text-text-h outline-none focus:border-accent focus:ring-2 focus:ring-accent-bg"
        @change="unitTouched = true"
      >
        <option v-for="u in UNITS" :key="u.key" :value="u.key">{{ u.label }}</option>
      </select>
    </div>

    <p v-if="parsedHint" class="text-xs text-accent" aria-live="polite">Vai adicionar: {{ parsedHint }}</p>
  </form>
</template>
