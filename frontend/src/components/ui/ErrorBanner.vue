<script setup>
import { CircleAlert, X } from '@lucide/vue'

defineProps({
  message: { type: String, required: true },
})

const emit = defineEmits(['dismiss'])
</script>

<template>
  <div
    role="alert"
    class="flex items-start gap-2 rounded-lg border border-danger/30 bg-danger-bg px-3 py-2 text-sm text-danger"
  >
    <CircleAlert class="mt-0.5 size-4 shrink-0" aria-hidden="true" />
    <p class="flex-1">{{ message }}</p>
    <slot />
    <button
      type="button"
      aria-label="Fechar aviso"
      class="grid size-5 shrink-0 cursor-pointer place-items-center rounded hover:opacity-70"
      @click="emit('dismiss')"
    >
      <X class="size-4" aria-hidden="true" />
    </button>
  </div>
</template>
