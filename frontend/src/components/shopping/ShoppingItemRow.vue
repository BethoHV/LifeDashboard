<script setup>
import { computed } from 'vue'
import { Minus, Pencil, Plus } from '@lucide/vue'
import { CATEGORY_BY_KEY } from '../../constants/categories'
import { MAX_QUANTITY, UNIT_BY_KEY } from '../../constants/units'
import { formatQuantity, roundQuantity } from '../../utils/format'

const props = defineProps({
  item: { type: Object, required: true },
  // Nos grupos por categoria o emoji já está no título do grupo
  showCategory: { type: Boolean, default: true },
})

// toggle: marcar "tenho em casa" / desmarcar "falta"
const emit = defineEmits(['toggle', 'quantity', 'edit'])

const category = computed(() => CATEGORY_BY_KEY[props.item.category] ?? null)
const busy = computed(() => Boolean(props.item.saving))
const step = computed(() => UNIT_BY_KEY[props.item.unit]?.step ?? 1)
const canDecrease = computed(() => roundQuantity(props.item.quantity - step.value) > 0)
const canIncrease = computed(() => roundQuantity(props.item.quantity + step.value) <= MAX_QUANTITY)

function change(direction) {
  emit('quantity', roundQuantity(props.item.quantity + direction * step.value))
}
</script>

<template>
  <li class="flex items-center gap-2 bg-inherit py-1.5" :class="{ 'opacity-60': busy }">
    <label class="flex min-w-0 flex-1 cursor-pointer items-center gap-3 py-1.5">
      <input
        type="checkbox"
        :checked="item.in_stock"
        :disabled="busy"
        :aria-label="`${item.name}: tenho em casa`"
        class="size-5 shrink-0 cursor-pointer accent-accent"
        @change="emit('toggle')"
      />
      <span v-if="showCategory && category" class="text-base leading-none" :title="category.label">
        {{ category.emoji }}
      </span>
      <span class="truncate text-[15px]" :class="item.in_stock ? 'text-text' : 'font-medium text-text-h'">
        {{ item.name }}
      </span>
    </label>

    <!-- Quanto comprar: só aparece no que está faltando -->
    <div
      v-if="!item.in_stock"
      class="flex shrink-0 items-center rounded-lg border border-border"
      role="group"
      :aria-label="`Quantidade de ${item.name}`"
    >
      <button
        type="button"
        :disabled="busy || !canDecrease"
        aria-label="Diminuir quantidade"
        class="grid size-9 cursor-pointer place-items-center rounded-s-lg text-text hover:text-text-h disabled:cursor-default disabled:opacity-30"
        @click="change(-1)"
      >
        <Minus class="size-3.5" aria-hidden="true" />
      </button>
      <span class="min-w-8 text-center text-sm whitespace-nowrap text-text-h tabular-nums" aria-live="polite">
        {{ formatQuantity(item.quantity, item.unit) }}
      </span>
      <button
        type="button"
        :disabled="busy || !canIncrease"
        aria-label="Aumentar quantidade"
        class="grid size-9 cursor-pointer place-items-center rounded-e-lg text-text hover:text-text-h disabled:cursor-default disabled:opacity-30"
        @click="change(1)"
      >
        <Plus class="size-3.5" aria-hidden="true" />
      </button>
    </div>

    <button
      type="button"
      :disabled="busy"
      :aria-label="`Editar ${item.name}`"
      class="grid size-9 shrink-0 cursor-pointer place-items-center rounded-lg text-text hover:bg-bg hover:text-text-h disabled:cursor-default"
      @click="emit('edit')"
    >
      <Pencil class="size-4" aria-hidden="true" />
    </button>
  </li>
</template>
