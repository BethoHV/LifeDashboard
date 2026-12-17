<script setup>
import { computed, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { storeToRefs } from 'pinia'
import { CalendarDays, ChefHat, ShoppingCart } from '@lucide/vue'
import { useShoppingStore } from '../stores/shopping'

const store = useShoppingStore()
const { items, loaded, error, pendingCount } = storeToRefs(store)

const now = new Date()
const today = new Intl.DateTimeFormat('pt-BR', {
  weekday: 'long',
  day: 'numeric',
  month: 'long',
}).format(now)

const greeting = (() => {
  const hour = now.getHours()
  if (hour < 12) return 'Bom dia'
  if (hour < 18) return 'Boa tarde'
  return 'Boa noite'
})()

const nextItems = computed(() => items.value.filter((item) => !item.done).slice(0, 4))

onMounted(() => {
  if (!loaded.value) store.fetchItems()
})
</script>

<template>
  <section class="mx-auto w-full max-w-5xl">
    <header class="mb-6">
      <p class="text-sm first-letter:uppercase">{{ today }}</p>
      <h1 class="text-2xl font-semibold text-text-h">{{ greeting }}!</h1>
    </header>

    <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <RouterLink
        to="/compras"
        class="group flex flex-col gap-3 rounded-xl border border-border bg-card p-5 transition-colors hover:border-accent"
      >
        <div class="flex items-center gap-2 text-text-h">
          <ShoppingCart class="size-5 text-accent" aria-hidden="true" />
          <h2 class="font-semibold">Compras</h2>
        </div>

        <p v-if="error && !loaded" class="text-sm text-danger">{{ error }}</p>
        <template v-else-if="loaded">
          <p>
            <span class="text-3xl font-semibold text-text-h tabular-nums">{{ pendingCount }}</span>
            <span class="ml-1.5 text-sm">{{ pendingCount === 1 ? 'item pendente' : 'itens pendentes' }}</span>
          </p>
          <ul v-if="nextItems.length" class="flex flex-col gap-1 text-sm">
            <li v-for="item in nextItems" :key="item.id" class="truncate">· {{ item.name }}</li>
          </ul>
          <p v-else class="text-sm">Tudo comprado 🎉</p>
        </template>
        <p v-else class="text-sm">Carregando…</p>
      </RouterLink>

      <RouterLink
        to="/agenda"
        class="flex flex-col gap-3 rounded-xl border border-dashed border-border p-5 transition-colors hover:border-text"
      >
        <div class="flex items-center gap-2 text-text-h">
          <CalendarDays class="size-5" aria-hidden="true" />
          <h2 class="font-semibold">Agenda</h2>
        </div>
        <p class="text-sm">Feriados e compromissos — em breve.</p>
      </RouterLink>

      <RouterLink
        to="/receitas"
        class="flex flex-col gap-3 rounded-xl border border-dashed border-border p-5 transition-colors hover:border-text"
      >
        <div class="flex items-center gap-2 text-text-h">
          <ChefHat class="size-5" aria-hidden="true" />
          <h2 class="font-semibold">Receitas</h2>
        </div>
        <p class="text-sm">Receitas ligadas à lista de compras — em breve.</p>
      </RouterLink>
    </div>
  </section>
</template>
