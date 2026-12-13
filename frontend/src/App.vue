<script setup>
import { RouterLink, RouterView } from 'vue-router'
import ProfileHeader from './core/ProfileHeader.vue'
import ReminderStatus from './core/ReminderStatus.vue'
import SignIn from './core/SignIn.vue'
import { token } from './core/session'
import { menu } from './modules'

// The trash belongs to every tool, so it always comes last.
const links = [...menu, { to: '/trash', label: 'Trash' }]
</script>

<template>
  <div v-if="token" class="page">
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
  max-width: 720px;
  margin: 0 auto;
  padding-bottom: 96px;
}

nav {
  display: flex;
  gap: 8px;
  padding: 16px 24px 0;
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
