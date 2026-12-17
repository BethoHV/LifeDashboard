<script setup>
import { RouterLink, RouterView } from 'vue-router'
import { CalendarDays, ChefHat, House, ShoppingCart } from '@lucide/vue'

const navItems = [
  { to: '/', label: 'Hoje', icon: House },
  { to: '/compras', label: 'Compras', icon: ShoppingCart },
  { to: '/agenda', label: 'Agenda', icon: CalendarDays },
  { to: '/receitas', label: 'Receitas', icon: ChefHat },
]
</script>

<template>
  <div class="min-h-dvh md:flex">
    <!-- Desktop: barra lateral -->
    <aside
      class="sticky top-0 hidden h-dvh w-60 shrink-0 flex-col gap-1 border-r border-border bg-card p-4 md:flex"
    >
      <p class="mb-4 px-3 py-2 text-lg font-semibold text-text-h">LifeDashboard</p>
      <nav aria-label="Principal" class="flex flex-col gap-1">
        <RouterLink
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          custom
          v-slot="{ href, navigate, isActive }"
        >
          <a
            :href="href"
            :aria-current="isActive ? 'page' : undefined"
            :class="[
              'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
              isActive ? 'bg-accent-bg text-accent' : 'text-text hover:bg-bg hover:text-text-h',
            ]"
            @click="navigate"
          >
            <component :is="item.icon" class="size-5" aria-hidden="true" />
            {{ item.label }}
          </a>
        </RouterLink>
      </nav>
    </aside>

    <main class="flex-1 px-4 pt-6 pb-28 sm:px-6 md:px-10 md:pt-10 md:pb-10">
      <RouterView />
    </main>

    <!-- Celular: barra de abas inferior -->
    <nav
      aria-label="Principal"
      class="fixed inset-x-0 bottom-0 z-30 grid grid-cols-4 border-t border-border bg-card/95 pb-[env(safe-area-inset-bottom)] backdrop-blur md:hidden"
    >
      <RouterLink
        v-for="item in navItems"
        :key="item.to"
        :to="item.to"
        custom
        v-slot="{ href, navigate, isActive }"
      >
        <a
          :href="href"
          :aria-current="isActive ? 'page' : undefined"
          :class="[
            'flex flex-col items-center gap-1 py-2.5 text-[11px] font-medium transition-colors',
            isActive ? 'text-accent' : 'text-text',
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
