<!-- The opening: the name, a counter, then the screen splits to show the page.
     Closing the desktop window plays it backwards. -->
<script setup>
import { onMounted, onUnmounted, ref } from 'vue'
import { closing, covered } from './preloader'
import WordMark from './WordMark.vue'

const emit = defineEmits(['done'])

const COUNT_MS = 2200
const HOLD_MS = 350
const EXIT_MS = 1100
// Backwards it is quicker. Together they fit in the time the desktop app waits.
const SHUT_MS = 500
const COUNT_DOWN_MS = 800

const date = new Date().toLocaleDateString(undefined, {
  month: 'long',
  day: 'numeric',
  year: 'numeric',
})

// Read once: each replay makes a new loader.
const backwards = closing.value
const progress = ref(backwards ? 1 : 0)
// Backwards, the halves start apart.
const leaving = ref(backwards)
let frame
let timer
let start

// Slow, fast, slow: the numbers speed up and settle.
const ease = (t) => (t < 0.5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2)

function count(now) {
  start ??= now
  const t = Math.min((now - start) / COUNT_MS, 1)
  progress.value = ease(t)
  if (t < 1) frame = requestAnimationFrame(count)
  else timer = setTimeout(leave, HOLD_MS)
}

function countDown(now) {
  start ??= now
  const t = Math.min((now - start) / COUNT_DOWN_MS, 1)
  progress.value = 1 - ease(t)
  if (t < 1) frame = requestAnimationFrame(countDown)
}

// The halves meet over the page, then the counter runs down and stays.
function shut() {
  leaving.value = false
  timer = setTimeout(() => {
    frame = requestAnimationFrame(countDown)
  }, SHUT_MS)
}

function leave() {
  if (leaving.value) return
  leaving.value = true
  covered.value = false
  cancelAnimationFrame(frame)
  clearTimeout(timer)
  timer = setTimeout(() => emit('done'), EXIT_MS)
}

// Any key or click skips the opening. The key still reaches the PIN box behind.
onMounted(() => {
  if (backwards) {
    // One frame with the halves apart first, so they are seen to close.
    frame = requestAnimationFrame(() => {
      frame = requestAnimationFrame(shut)
    })
    return
  }
  frame = requestAnimationFrame(count)
  window.addEventListener('keydown', leave)
  window.addEventListener('pointerdown', leave)
})
onUnmounted(() => {
  cancelAnimationFrame(frame)
  clearTimeout(timer)
  window.removeEventListener('keydown', leave)
  window.removeEventListener('pointerdown', leave)
})
</script>

<template>
  <div
    class="loader"
    :class="{ leaving, backwards }"
    role="status"
    :aria-label="backwards ? 'Closing JCentic Hub' : 'Opening JCentic Hub'"
  >
    <div class="curtain top"></div>
    <div class="curtain bottom"></div>

    <div class="stage" aria-hidden="true">
      <div class="meta">
        <span>Personal tools</span>
        <span>{{ date }}</span>
      </div>

      <!-- Backwards, the letters start to sink so the last is gone as the count ends. -->
      <WordMark class="name" :delay="backwards ? 0.35 : 0.15" :backwards="backwards" />

      <div class="foot">
        <div class="counter">
          {{ String(Math.round(progress * 100)).padStart(2, '0') }}<span class="percent">%</span>
        </div>
        <div class="line"><div :style="{ transform: `scaleX(${progress})` }"></div></div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.loader {
  --ink: #0e0e0e;
  --paper: #f5f5f0;
  --curtain: cubic-bezier(0.76, 0, 0.24, 1);
  position: fixed;
  inset: 0;
  z-index: 10;
  overflow: hidden;
  color: var(--paper);
  font-family: 'Segoe UI Variable Display', 'Segoe UI', system-ui, sans-serif;
}

/* Two halves that part, with film grain made in the browser. */
.curtain {
  position: absolute;
  left: 0;
  right: 0;
  height: calc(50% + 1px);
  background: var(--ink)
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 0.09 0'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)'/%3E%3C/svg%3E");
  transition: transform 0.8s var(--curtain) 0.3s;
}

.top {
  top: 0;
}

.bottom {
  bottom: 0;
}

.leaving .top {
  transform: translateY(-100%);
}

.leaving .bottom {
  transform: translateY(100%);
}

.backwards .curtain {
  transition: transform 0.5s var(--curtain);
}

.stage {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: clamp(20px, 4vw, 56px);
  transition:
    opacity 0.3s ease-out,
    transform 0.4s var(--curtain);
}

.leaving .stage {
  opacity: 0;
  transform: scale(1.04);
}

/* The words wait until the halves have nearly met. */
.backwards .stage {
  transition-delay: 0.3s;
}

.meta {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  font-size: 12px;
  letter-spacing: 0.04em;
  opacity: 0.6;
}

.name {
  font-size: clamp(44px, 11vw, 148px);
}

.foot {
  display: grid;
  gap: 16px;
}

.counter {
  font-size: clamp(72px, 16vw, 208px);
  font-weight: 700;
  line-height: 0.85;
  letter-spacing: -0.05em;
  font-variant-numeric: tabular-nums;
}

.percent {
  margin-left: 0.08em;
  font-size: 0.28em;
  font-weight: 400;
  vertical-align: top;
}

.line {
  height: 1px;
  background: rgb(245 245 240 / 18%);
}

.line div {
  height: 1px;
  background: var(--paper);
  transform-origin: left;
}
</style>
