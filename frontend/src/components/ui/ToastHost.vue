<script setup>
import { storeToRefs } from 'pinia'
import { X } from '@lucide/vue'
import { useToastStore } from '../../stores/toast'

const toastStore = useToastStore()
const { toast } = storeToRefs(toastStore)
</script>

<template>
  <!-- No celular fica acima da barra de abas; no web, no canto inferior direito -->
  <div
    role="status"
    aria-live="polite"
    class="pointer-events-none fixed inset-x-4 bottom-[calc(5.5rem+env(safe-area-inset-bottom))] z-50 flex justify-center lg:inset-x-auto lg:right-6 lg:bottom-6"
  >
    <Transition name="toast">
      <div
        v-if="toast"
        :key="toast.id"
        class="pointer-events-auto flex w-full max-w-md items-center gap-3 rounded-xl bg-text-h px-4 py-3 text-sm text-bg shadow-lg lg:w-80"
      >
        <p class="flex-1">{{ toast.message }}</p>
        <button
          v-if="toast.actionLabel"
          type="button"
          class="shrink-0 cursor-pointer font-semibold underline underline-offset-2"
          @click="toastStore.runAction"
        >
          {{ toast.actionLabel }}
        </button>
        <button
          type="button"
          aria-label="Fechar aviso"
          class="grid size-6 shrink-0 cursor-pointer place-items-center rounded opacity-70 hover:opacity-100"
          @click="toastStore.dismiss"
        >
          <X class="size-4" aria-hidden="true" />
        </button>
      </div>
    </Transition>
  </div>
</template>
