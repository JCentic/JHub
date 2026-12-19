<script setup>
import { RouterView } from 'vue-router'
import AppFrame from './core/AppFrame.vue'
import { launch } from './core/launch'
import OpeningDoors from './core/OpeningDoors.vue'
import OpeningLoader from './core/OpeningLoader.vue'
import { playing, run } from './core/preloader'
import SignIn from './core/SignIn.vue'
import { token } from './core/session'

const HOME = { to: '/', label: 'Home' }
</script>

<template>
  <RouterView v-if="token" v-slot="{ Component, route }">
    <Transition :name="launch.name" mode="out-in">
      <component :is="Component" v-if="route.name === 'home'" key="home" class="home" />
      <AppFrame
        v-else
        key="app"
        :back="route.meta.back ?? HOME"
        :wide="route.meta.wide"
        :style="{ transformOrigin: launch.origin }"
      >
        <component :is="Component" />
      </AppFrame>
    </Transition>
  </RouterView>
  <SignIn v-else />
  <OpeningLoader v-if="playing" :key="run" @done="playing = false" />
  <OpeningDoors />
</template>

<style>
/* Home to app: the app grows out of its icon. */
.open-leave-active,
.page-enter-active,
.page-leave-active {
  transition: opacity 0.1s ease-out;
}

.open-enter-active {
  transition:
    opacity 0.2s cubic-bezier(0.23, 1, 0.32, 1),
    transform 0.25s cubic-bezier(0.23, 1, 0.32, 1);
}

.open-enter-from {
  opacity: 0;
  transform: scale(0.2);
}

/* App to home: it shrinks back. */
.close-leave-active {
  transition:
    opacity 0.18s ease-out,
    transform 0.2s cubic-bezier(0.23, 1, 0.32, 1);
}

.close-leave-to {
  opacity: 0;
  transform: scale(0.2);
}

.close-enter-active {
  transition: opacity 0.12s ease-out;
}

.open-leave-to,
.page-enter-from,
.page-leave-to,
.close-enter-from {
  opacity: 0;
}
</style>
