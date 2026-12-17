<script setup>
import { RouterLink, RouterView, useRoute } from 'vue-router'
import { CalendarDays, ChefHat, House, ShoppingCart } from '@lucide/vue'

const route = useRoute()

// A aba fica ativa também nas subpáginas (ex.: /agenda/2026-12)
function isActive(to) {
  return to === '/' ? route.path === '/' : route.path === to || route.path.startsWith(`${to}/`)
}

const navItems = [
  { to: '/', label: 'Hoje', icon: House },
  { to: '/compras', label: 'Compras', icon: ShoppingCart },
  { to: '/agenda', label: 'Agenda', icon: CalendarDays },
  { to: '/receitas', label: 'Receitas', icon: ChefHat },
]
</script>

<template>
  <div class="min-h-dvh">
    <main class="px-4 pt-6 pb-28 sm:px-6">
      <RouterView />
    </main>

    <!-- Barra de abas inferior -->
    <nav
      aria-label="Principal"
      class="fixed inset-x-0 bottom-0 z-30 grid grid-cols-4 border-t border-border bg-card/95 pb-[env(safe-area-inset-bottom)] backdrop-blur"
    >
      <RouterLink
        v-for="item in navItems"
        :key="item.to"
        :to="item.to"
        custom
        v-slot="{ href, navigate }"
      >
        <a
          :href="href"
          :aria-current="isActive(item.to) ? 'page' : undefined"
          :class="[
            'flex flex-col items-center gap-1 py-2.5 text-[11px] font-medium transition-colors',
            isActive(item.to) ? 'text-accent' : 'text-text',
          ]"
          @click="navigate"
        >
          <component :is="item.icon" class="size-6" aria-hidden="true" />
          {{ item.label }}
        </a>
      </RouterLink>
    </nav>
  </div>
</template>
