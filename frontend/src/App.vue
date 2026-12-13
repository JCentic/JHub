<script setup>
import { RouterView } from 'vue-router'
import ProfileHeader from './core/ProfileHeader.vue'
import SignIn from './core/SignIn.vue'
import { token } from './core/session'
</script>

<template>
  <div v-if="token" class="page">
    <ProfileHeader />
    <RouterView />
  </div>
  <SignIn v-else />
</template>

<style scoped>
.page {
  max-width: 720px;
  margin: 0 auto;
  padding-bottom: 96px;
}
</style>
