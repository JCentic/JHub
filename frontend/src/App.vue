<script setup>
import { RouterLink, RouterView, useRoute } from 'vue-router'
import ProfileHeader from './core/ProfileHeader.vue'
import ReminderStatus from './core/ReminderStatus.vue'
import SignIn from './core/SignIn.vue'
import { token } from './core/session'
import { menu } from './modules'

const route = useRoute()

// The trash belongs to every tool, so it always comes last.
const links = [...menu, { to: '/trash', label: 'Trash' }]
</script>

<template>
  <RouterView v-if="token && route.meta.bare" />
  <div v-else-if="token" class="page">
    <RouterLink to="/" class="to-tools">← Tools</RouterLink>
    <ProfileHeader />
    <nav aria-label="Pages">
      <RouterLink v-for="link in links" :key="link.to" :to="link.to" class="pill">
        {{ link.label }}
      </RouterLink>
    </nav>
    <RouterView />
    <ReminderStatus />
  </div>
  <SignIn v-else />
</template>

<style scoped>
.page {
  position: relative;
  max-width: 720px;
  margin: 0 auto;
  padding-bottom: 96px;
}

nav {
  display: flex;
  gap: 8px;
  padding: 16px 24px 0;
}

/* On the cover, top left, opposite "Change cover". */
.to-tools {
  position: absolute;
  top: 12px;
  left: 12px;
  z-index: 1;
  padding: 4px 12px;
  border-radius: 999px;
  background: var(--bg);
  color: var(--text);
  font-size: 12px;
  text-decoration: none;
}

nav a {
  color: var(--muted);
  text-decoration: none;
}

nav a.router-link-exact-active {
  background: var(--accent);
  color: #fff;
}
</style>
