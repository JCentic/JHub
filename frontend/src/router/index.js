import { createRouter, createWebHistory } from 'vue-router'
import { externalRoutes } from '../core/external'
import HomePage from '../core/HomePage.vue'
import { followRoutes } from '../core/launch'
import SettingsPage from '../core/SettingsPage.vue'
import TrashPage from '../core/TrashPage.vue'
import { routes, tools } from '../modules'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomePage, props: { tools } },
    ...routes,
    ...externalRoutes,
    { path: '/trash', name: 'trash', component: TrashPage },
    { path: '/settings', name: 'settings', component: SettingsPage, props: { tools } },
    { path: '/:rest(.*)', redirect: '/' },
  ],
})
followRoutes(router)

export default router
