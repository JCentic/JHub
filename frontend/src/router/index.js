import { createRouter, createWebHistory } from 'vue-router'
import HomePage from '../core/HomePage.vue'
import TrashPage from '../core/TrashPage.vue'
import { routes, tools } from '../modules'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomePage, props: { tools }, meta: { bare: true } },
    ...routes,
    { path: '/trash', name: 'trash', component: TrashPage },
    { path: '/:rest(.*)', redirect: '/' },
  ],
})

export default router
