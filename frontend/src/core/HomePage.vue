<!-- The tools, laid out like a game console's menu. -->
<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { lock } from './lock'
import { loadPictures, pictures } from './profile'
import { loadXp, xp } from './xp'

const props = defineProps({
  // Each has name, to, icon (an SVG path) and summary() returning a line of text.
  tools: { type: Array, required: true },
})

const selected = ref(0)
const tool = computed(() => props.tools[selected.value])
const summaries = reactive({})

const clock = ref('')
function tick() {
  clock.value = new Date().toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })
}

let timer
onMounted(() => {
  tick()
  timer = setInterval(tick, 10_000)
  loadXp()
  loadPictures().catch(() => {})
  for (const each of props.tools) {
    each
      .summary()
      .then((text) => (summaries[each.name] = text))
      .catch((problem) => (summaries[each.name] = problem.message))
  }
})
onUnmounted(() => clearInterval(timer))
</script>

<template>
  <main>
    <header>
      <div class="who">
        <img v-if="pictures.picture" :src="pictures.picture" alt="Your picture" />
        <span v-else class="initials head" aria-hidden="true">JH</span>
        <div>
          <div class="head name">JHub</div>
          <div v-if="xp" class="level">Level {{ xp.level }}</div>
        </div>
      </div>
      <div class="actions">
        <span class="clock">{{ clock }}</span>
        <RouterLink to="/trash" class="round" aria-label="Trash" title="Trash">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3" />
          </svg>
        </RouterLink>
        <button class="pill lock" @click="lock">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M6 11h12v9H6zM9 11V7a3 3 0 0 1 6 0v4" />
          </svg>
          Lock
        </button>
      </div>
    </header>

    <ul class="shelf">
      <li v-for="(each, index) in tools" :key="each.name">
        <RouterLink
          :to="each.to"
          class="tile"
          :class="{ on: index === selected }"
          :aria-label="`Open ${each.name}`"
          @focus="selected = index"
          @mouseenter="selected = index"
        >
          <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="each.icon" /></svg>
        </RouterLink>
      </li>
      <!-- Where the next tool will go. -->
      <li class="slot" aria-hidden="true">+</li>
      <li class="slot faint" aria-hidden="true"></li>
    </ul>

    <section v-if="tool" aria-live="polite">
      <h1>{{ tool.name }}</h1>
      <p>{{ summaries[tool.name] ?? 'Loading…' }}</p>
      <RouterLink :to="tool.to" class="pill open">Open</RouterLink>
    </section>
  </main>
</template>

<style scoped>
main {
  max-width: 900px;
  margin: 0 auto;
  padding: 24px;
}

header,
.who,
.actions {
  display: flex;
  align-items: center;
}

header {
  justify-content: space-between;
  gap: 16px;
}

.who {
  gap: 12px;
}

.who img,
.initials {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  border: 3px solid var(--success);
  object-fit: cover;
}

.initials {
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--accent);
  color: #fff;
}

.name {
  font-size: 17px;
}

.level {
  font-size: 12px;
  color: var(--muted);
}

.actions {
  gap: 8px;
}

.round {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  color: var(--text);
}

.round:hover {
  background: var(--track);
}

.clock {
  margin-right: 8px;
}

.lock {
  display: flex;
  align-items: center;
  gap: 8px;
}

.shelf {
  display: flex;
  align-items: center;
  gap: 16px;
  margin: 48px 0 24px;
  padding: 8px;
  overflow-x: auto;
  list-style: none;
}

.tile,
.slot {
  display: flex;
  flex: none;
  align-items: center;
  justify-content: center;
  border-radius: 28px;
}

.tile {
  width: 144px;
  height: 144px;
  background: var(--accent);
  color: #fff;
  transition:
    width 0.25s cubic-bezier(0.3, 1.3, 0.5, 1),
    height 0.25s cubic-bezier(0.3, 1.3, 0.5, 1);
}

.tile.on {
  width: 184px;
  height: 184px;
  border: 4px solid var(--text);
}

.tile:active {
  transform: scale(0.95);
}

.slot {
  width: 128px;
  height: 128px;
  background: var(--surface);
  color: var(--muted);
  font-size: 38px;
}

.faint {
  opacity: 0.5;
}

svg {
  width: 24px;
  height: 24px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.tile svg {
  width: 56px;
  height: 56px;
}

h1 {
  font-size: 38px;
}

p {
  margin: 4px 0 16px;
  color: var(--muted);
}

.open {
  display: inline-block;
  background: var(--text);
  color: var(--bg);
  padding: 8px 48px;
  text-decoration: none;
}
</style>
