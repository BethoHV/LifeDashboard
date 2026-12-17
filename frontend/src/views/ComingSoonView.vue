<script setup>
import { useRoute } from 'vue-router'
import { Hammer } from '@lucide/vue'

defineProps({
  description: { type: String, default: '' },
})

const route = useRoute()
</script>

<template>
  <section class="mx-auto flex w-full max-w-2xl flex-col items-center gap-3 py-16 text-center">
    <div class="grid size-14 place-items-center rounded-2xl bg-accent-bg text-accent">
      <Hammer class="size-7" aria-hidden="true" />
    </div>
    <h1 class="text-2xl font-semibold text-text-h">{{ route.meta.title }}</h1>
    <p class="max-w-sm text-sm">{{ description }}</p>
    <p class="text-xs uppercase tracking-wide opacity-70">Em construção</p>
  </section>
</template>
