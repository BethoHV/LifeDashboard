import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView, meta: { title: 'Hoje' } },
  {
    path: '/compras',
    name: 'shopping',
    component: () => import('../views/ShoppingView.vue'),
    meta: { title: 'Compras' },
  },
  {
    path: '/agenda',
    name: 'calendar',
    component: () => import('../views/ComingSoonView.vue'),
    meta: { title: 'Agenda' },
    props: { description: 'Calendário com feriados, compromissos e lembretes.' },
  },
  {
    path: '/receitas',
    name: 'recipes',
    component: () => import('../views/ComingSoonView.vue'),
    meta: { title: 'Receitas' },
    props: { description: 'Suas receitas, com ingredientes indo direto para a lista de compras.' },
  },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} · LifeDashboard` : 'LifeDashboard'
})

export default router
