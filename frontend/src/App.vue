<script setup>
import ShoppingList from './components/ShoppingList.vue'
</script>

<template>
  <div class="flex min-h-screen">
    <main class="flex-1 flex flex-col items-center justify-center p-10">
      <h1 class="text-4xl font-semibold text-text-h mb-2">LifeDashboard</h1>
      <p class="text-text opacity-50 text-[15px]">Calendário e lembretes em breve...</p>
    </main>
    <aside class="w-80 p-2 border-l border-border flex items-start justify-center">
      <ShoppingList />
    </aside>
  </div>
</template>
