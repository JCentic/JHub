<!-- Around every app: the way back, the time, and rewards. -->
<script setup>
import { RouterLink } from 'vue-router'
import { clockText, useClock } from './clock'
import RewardPop from './RewardPop.vue'

defineProps({
  // Where the top left button goes: {to, label}.
  back: { type: Object, required: true },
})

const now = useClock()
</script>

<template>
  <div class="app">
    <header>
      <RouterLink :to="back.to" class="pill back">‹ {{ back.label }}</RouterLink>
      <span class="clock">{{ clockText(now) }}</span>
    </header>
    <Transition name="page" mode="out-in">
      <slot />
    </Transition>
    <RewardPop />
  </div>
</template>

<style scoped>
.app {
  min-height: 100vh;
  max-width: 760px;
  margin: 0 auto;
  padding-bottom: 96px;
}

header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px 0;
}

.back {
  color: var(--text);
  text-decoration: none;
}

.clock {
  font-size: 12px;
  color: var(--muted);
}
</style>
