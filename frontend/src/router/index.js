import { createRouter, createWebHistory } from 'vue-router'
import TrashPage from '../core/TrashPage.vue'
import { routes } from '../modules'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [...routes, { path: '/trash', name: 'trash', component: TrashPage }],
})

export default router
