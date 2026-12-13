<!-- "+XP" when XP goes up, and the bigger moment for a new level. -->
<script setup>
import { nextTick, onUnmounted, ref, useTemplateRef, watch } from 'vue'
import { xp } from './xp'

const gain = ref(null)
const level = ref(null)
const dialog = useTemplateRef('dialog')
let timer

watch(xp, async (now, before) => {
  if (!now || !before || now.total <= before.total) return
  if (now.level > before.level) {
    level.value = now.level
    await nextTick()
    dialog.value.showModal()
    return
  }
  gain.value = { key: now.total, text: `+${now.total - before.total} XP` }
  clearTimeout(timer)
  timer = setTimeout(() => (gain.value = null), 1400)
})
onUnmounted(() => clearTimeout(timer))
</script>

<template>
  <div class="area" role="status">
    <span v-if="gain" :key="gain.key" class="gain head">{{ gain.text }}</span>
  </div>
  <dialog
    v-if="level"
    ref="dialog"
    class="level-up"
    aria-labelledby="level-title"
    @close="level = null"
    @click="dialog.close()"
  >
    <span class="ring head" aria-hidden="true">{{ level }}</span>
    <h2 id="level-title">Level up! You are level {{ level }}</h2>
    <button class="pill pill-primary" autofocus>Nice</button>
  </dialog>
</template>

<style scoped>
.area {
  position: fixed;
  top: 24px;
  left: 0;
  right: 0;
  z-index: 2;
  display: flex;
  justify-content: center;
  pointer-events: none;
}

.gain {
  padding: 8px 24px;
  border-radius: 999px;
  background: var(--success);
  color: var(--bg);
  font-size: 22px;
  animation: pop 1.4s cubic-bezier(0.23, 1, 0.32, 1) both;
}

.level-up {
  text-align: center;
  cursor: pointer;
}

.level-up[open] {
  display: grid;
  justify-items: center;
  gap: 16px;
}

.ring {
  width: 144px;
  height: 144px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 12px solid var(--success);
  border-radius: 50%;
  font-size: 44px;
  animation: grow 0.5s cubic-bezier(0.3, 1.5, 0.5, 1) both;
}

@keyframes pop {
  0% {
    opacity: 0;
    transform: scale(0.9);
  }
  18% {
    opacity: 1;
    transform: scale(1.12);
  }
  30%,
  75% {
    opacity: 1;
    transform: scale(1);
  }
  100% {
    opacity: 0;
    transform: translateY(-10px);
  }
}

@keyframes grow {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
}
</style>
