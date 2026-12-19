<!-- The home screen, like a phone: wallpaper, widgets and apps. -->
<script setup>
import { computed, onMounted, reactive } from 'vue'
import { RouterLink } from 'vue-router'
import { clockText, useClock } from './clock'
import { externalApps } from './external'
import { from } from './launch'
import { lock } from './lock'
import { arriving, replay } from './preloader'
import { loadPictures, pictures } from './profile'

const props = defineProps({
  // Each has name, short, to, icon (an SVG path), widget and badge().
  tools: { type: Array, required: true },
})

// Apps that belong to JHub itself rather than to one tool.
const SYSTEM = [
  {
    short: 'Trash',
    to: '/trash',
    icon: 'M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3',
    color: 'var(--track)',
  },
  {
    short: 'Settings',
    to: '/settings',
    icon: 'M4 7h10M18 7h2M14 5v4M4 17h4M12 17h8M8 15v4',
    color: '#4a4e63',
  },
]
const apps = computed(() => [...props.tools, ...externalApps, ...SYSTEM])
const badges = reactive({})
// Decided once, so coming back from an app does not replay it.
const arrive = arriving.value

const now = useClock()
const date = computed(() =>
  now.value.toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' }),
)

onMounted(() => {
  loadPictures().catch(() => {})
  for (const tool of props.tools) {
    tool
      .badge()
      .then((count) => (badges[tool.to] = count))
      .catch(() => {})
  }
})
</script>

<template>
  <main :class="{ arrive }">
    <img v-if="pictures.cover" class="wallpaper" :src="pictures.cover" alt="" />
    <svg
      v-else
      class="wallpaper"
      viewBox="0 0 640 400"
      preserveAspectRatio="xMidYMid slice"
      aria-hidden="true"
    >
      <rect width="640" height="400" fill="#22306b" />
      <circle cx="540" cy="40" r="150" fill="#3d7bff" />
      <circle cx="540" cy="40" r="86" fill="#7fa8ff" />
      <path d="M0 400 L170 250 L290 330 L430 210 L640 400Z" fill="#121a45" />
    </svg>
    <div class="shade"></div>

    <div class="screen">
      <header>
        <span class="brand head">JCentic Hub</span>
      </header>

      <div class="time">
        <div class="head big">{{ clockText(now) }}</div>
        <h1>{{ date }}</h1>
      </div>

      <div class="widgets">
        <component :is="tool.widget" v-for="tool in tools" :key="tool.to" />
      </div>

      <nav aria-label="Apps">
        <RouterLink
          v-for="(app, index) in apps"
          :key="app.to"
          :to="app.to"
          class="icon"
          :style="{ '--order': index }"
          @click="from"
        >
          <span class="tile" :style="{ background: app.color }">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="app.icon" /></svg>
            <span v-if="badges[app.to]" class="badge head">
              {{ badges[app.to] }}<span class="hidden"> overdue</span>
            </span>
          </span>
          {{ app.short }}
        </RouterLink>
        <!-- Where the next tool will go. -->
        <span class="icon soon" aria-hidden="true">
          <span class="tile">+</span>
          Soon
        </span>
      </nav>

      <button class="pill lock" @click="lock">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M6 11h12v9H6zM9 11V7a3 3 0 0 1 6 0v4" />
        </svg>
        Lock
      </button>
      <button class="replay" @click="replay">Replay Loader</button>
    </div>
  </main>
</template>

<style scoped>
main {
  position: relative;
  min-height: 100vh;
  display: flex;
}

.wallpaper,
.shade {
  position: fixed;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* Keeps the text readable on any picture. */
.shade {
  background: rgb(8 9 14 / 50%);
}

.screen {
  position: relative;
  width: 100%;
  max-width: 640px;
  margin: 0 auto;
  padding: 16px 24px 24px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

header {
  display: flex;
  justify-content: center;
}

.brand {
  font-size: 22px;
}

.time {
  text-align: center;
}

.big {
  font-size: 56px;
  line-height: 1;
}

h1 {
  font: inherit;
  letter-spacing: normal;
  font-size: 17px;
}

.widgets {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 12px;
}

nav {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 24px;
  margin-top: 8px;
}

.icon {
  width: 80px;
  display: grid;
  justify-items: center;
  gap: 8px;
  color: var(--text);
  text-decoration: none;
}

.tile {
  position: relative;
  width: 72px;
  height: 72px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 20px;
  color: #fff;
  transition: transform 0.15s cubic-bezier(0.23, 1, 0.32, 1);
}

a.icon:active .tile {
  transform: scale(0.92);
}

@media (hover: hover) {
  a.icon:hover .tile {
    transform: scale(1.06);
  }
}

.soon .tile {
  border: 2px dashed var(--muted);
  font-size: 28px;
}

.badge {
  position: absolute;
  top: -6px;
  right: -6px;
  min-width: 22px;
  padding: 0 6px;
  border-radius: 999px;
  background: var(--danger);
  color: var(--bg);
  font-size: 12px;
  text-align: center;
}

.hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}

.tile svg {
  width: 32px;
  height: 32px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.replay {
  position: fixed;
  right: 16px;
  bottom: 16px;
  padding: 4px 12px;
  border-radius: 999px;
  background: var(--bg);
  font-size: 12px;
  color: var(--muted);
}

/* With "reduce motion" on, the loader never plays. */
@media (prefers-reduced-motion: reduce) {
  .replay {
    display: none;
  }
}

/* The entrance: the wallpaper settles back while everything lands in turn. */
main.arrive {
  animation: no-scroll 2.4s both;
}

/* No scrollbars while things are still oversized or below the screen. */
@keyframes no-scroll {
  from,
  99% {
    overflow: clip;
  }
}

.arrive .wallpaper {
  animation: settle 1.8s cubic-bezier(0.16, 1, 0.3, 1) 0.35s both;
}

.arrive header {
  animation: land 0.9s cubic-bezier(0.16, 1, 0.3, 1) 0.55s both;
}

.arrive .time {
  animation: zoom-in 1.1s cubic-bezier(0.16, 1, 0.3, 1) 0.6s both;
}

.arrive .widgets {
  animation: land 0.9s cubic-bezier(0.16, 1, 0.3, 1) 0.75s both;
}

.arrive .icon {
  animation: land 0.8s cubic-bezier(0.3, 1.3, 0.5, 1) both;
  animation-delay: calc(0.85s + var(--order, 4) * 0.08s);
}

.arrive .lock {
  animation: land 0.8s cubic-bezier(0.16, 1, 0.3, 1) 1.2s both;
}

@keyframes settle {
  from {
    transform: scale(1.3);
  }
}

@keyframes zoom-in {
  from {
    opacity: 0;
    transform: scale(1.6);
  }
}

@keyframes land {
  from {
    opacity: 0;
    transform: translateY(64px) scale(0.92);
  }
}

.lock {
  display: flex;
  align-items: center;
  gap: 8px;
  align-self: center;
  margin-top: auto;
  background: var(--bg);
}

.lock svg {
  width: 20px;
  height: 20px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}
</style>
