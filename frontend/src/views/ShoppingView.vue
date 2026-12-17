<script setup>
import { storeToRefs } from 'pinia'
import { useShoppingStore } from '../stores/shopping'
import ShoppingList from '../components/shopping/ShoppingList.vue'

const { summary } = storeToRefs(useShoppingStore())
</script>

<template>
  <section class="mx-auto w-full max-w-2xl">
    <header class="mb-5">
      <h1 class="text-2xl font-semibold text-text-h">Lista de compras</h1>
      <p v-if="summary" class="mt-1 text-sm">{{ summary }}</p>
    </header>

    <div class="rounded-xl border border-border bg-card p-4">
      <ShoppingList />
    </div>
  </section>
</template>
