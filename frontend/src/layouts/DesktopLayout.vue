<script setup>
import { storeToRefs } from 'pinia'
import { CalendarDays } from '@lucide/vue'
import { useShoppingStore } from '../stores/shopping'
import { useToday } from '../composables/useToday'
import ShoppingList from '../components/shopping/ShoppingList.vue'

const { summary } = storeToRefs(useShoppingStore())
const { date, greeting } = useToday()
</script>

<template>
  <div class="flex h-dvh">
    <!-- Centro: agenda -->
    <main class="flex min-w-0 flex-1 flex-col gap-6 overflow-y-auto p-10">
      <header>
        <h1 class="text-3xl font-semibold text-text-h">LifeDashboard</h1>
        <p class="mt-1 text-sm first-letter:uppercase">{{ greeting }} · {{ date }}</p>
      </header>

      <section
        aria-labelledby="agenda-title"
        class="flex flex-1 flex-col items-center justify-center gap-3 rounded-2xl border border-dashed border-border p-10 text-center"
      >
        <div class="grid size-14 place-items-center rounded-2xl bg-accent-bg text-accent">
          <CalendarDays class="size-7" aria-hidden="true" />
        </div>
        <h2 id="agenda-title" class="text-xl font-semibold text-text-h">Agenda</h2>
        <p class="max-w-sm text-sm">Calendário com feriados, compromissos e lembretes — em breve.</p>
      </section>
    </main>

    <!-- Direita: lista de compras -->
    <aside
      aria-labelledby="shopping-title"
      class="flex h-dvh w-96 shrink-0 flex-col gap-4 overflow-y-auto border-l border-border bg-card p-5"
    >
      <header>
        <h2 id="shopping-title" class="text-lg font-semibold text-text-h">Lista de compras</h2>
        <p v-if="summary" class="mt-0.5 text-sm">{{ summary }}</p>
      </header>

      <ShoppingList />
    </aside>
  </div>
</template>
