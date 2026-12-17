<script setup>
import { useMediaQuery } from './composables/useMediaQuery'
import DesktopLayout from './layouts/DesktopLayout.vue'
import MobileLayout from './layouts/MobileLayout.vue'
import ToastHost from './components/ui/ToastHost.vue'

// A partir de 1024px (breakpoint `lg` do Tailwind) usa o layout web:
// agenda no centro e lista de compras à direita. Abaixo disso, o layout
// mobile com páginas e barra de abas.
const isDesktop = useMediaQuery('(min-width: 1024px)')
</script>

<template>
  <DesktopLayout v-if="isDesktop" />
  <MobileLayout v-else />
  <ToastHost />
</template>
