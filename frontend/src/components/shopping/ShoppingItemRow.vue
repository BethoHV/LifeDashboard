<script setup>
import { computed } from 'vue'
import { Minus, Plus, X } from '@lucide/vue'
import { CATEGORY_BY_KEY } from '../../constants/categories'

const props = defineProps({
  item: { type: Object, required: true },
})

const emit = defineEmits(['toggle', 'quantity', 'remove'])

const category = computed(() => CATEGORY_BY_KEY[props.item.category] ?? null)
const busy = computed(() => Boolean(props.item.saving))
</script>

<template>
  <li class="flex items-center gap-2 py-2" :class="{ 'opacity-60': busy }">
    <label class="flex min-w-0 flex-1 cursor-pointer items-center gap-3 py-1">
      <input
        type="checkbox"
        :checked="item.done"
        :disabled="busy"
        class="size-5 shrink-0 cursor-pointer accent-accent"
        @change="emit('toggle')"
      />
      <span v-if="category" class="text-base leading-none" :title="category.label">
        {{ category.emoji }}
      </span>
      <span
        class="truncate text-[15px]"
        :class="item.done ? 'text-text line-through opacity-60' : 'text-text-h'"
      >
        {{ item.name }}
      </span>
    </label>

    <div
      class="flex shrink-0 items-center rounded-lg border border-border"
      role="group"
      :aria-label="`Quantidade de ${item.name}`"
    >
      <button
        type="button"
        :disabled="busy || item.quantity <= 1"
        aria-label="Diminuir quantidade"
        class="grid size-9 cursor-pointer place-items-center rounded-s-lg text-text hover:text-text-h disabled:cursor-default disabled:opacity-30"
        @click="emit('quantity', item.quantity - 1)"
      >
        <Minus class="size-3.5" aria-hidden="true" />
      </button>
      <span class="min-w-6 text-center text-sm text-text-h tabular-nums" aria-live="polite">
        {{ item.quantity }}
      </span>
      <button
        type="button"
        :disabled="busy || item.quantity >= 999"
        aria-label="Aumentar quantidade"
        class="grid size-9 cursor-pointer place-items-center rounded-e-lg text-text hover:text-text-h disabled:cursor-default disabled:opacity-30"
        @click="emit('quantity', item.quantity + 1)"
      >
        <Plus class="size-3.5" aria-hidden="true" />
      </button>
    </div>

    <button
      type="button"
      :disabled="busy"
      :aria-label="`Remover ${item.name}`"
      class="grid size-9 shrink-0 cursor-pointer place-items-center rounded-lg text-text hover:bg-danger-bg hover:text-danger disabled:cursor-default"
      @click="emit('remove')"
    >
      <X class="size-4" aria-hidden="true" />
    </button>
  </li>
</template>
