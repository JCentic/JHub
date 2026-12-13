<script setup>
import { xpGain } from '../../core/xp'
import { reason, reasonColor } from './format'

defineProps({ task: { type: Object, required: true } })
defineEmits(['finish', 'edit'])
</script>

<template>
  <li>
    <span class="tile head" aria-hidden="true">{{ (task.tag || task.title).charAt(0) }}</span>
    <button class="body" :title="`Edit ${task.title}`" @click="$emit('edit', task)">
      <span class="title head">{{ task.title }}</span>
      <span class="why" :style="{ color: reasonColor(task) }">{{ reason(task) }}</span>
    </button>
    <span class="worth head">
      <template v-if="xpGain(task.xp)">+{{ xpGain(task.xp) }} XP</template>
    </span>
    <button class="check" :aria-label="`Finish ${task.title}`" @click="$emit('finish', task)">
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M5 13l4 4L19 7" />
      </svg>
    </button>
  </li>
</template>

<style scoped>
li {
  display: grid;
  grid-template-columns: 48px minmax(0, 1fr) auto 40px;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 20px;
  background: var(--surface);
}

.tile {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 14px;
  background: var(--track);
  font-size: 22px;
  text-transform: uppercase;
}

.body {
  display: grid;
  text-align: left;
  overflow-wrap: anywhere;
}

.title {
  font-size: 17px;
}

.why {
  font-size: 12px;
}

.worth {
  font-size: 14px;
  color: var(--success);
}

.check {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 3px solid var(--track);
  border-radius: 50%;
  color: var(--muted);
}

.check:hover {
  border-color: var(--success);
  color: var(--success);
}

svg {
  width: 20px;
  height: 20px;
  fill: none;
  stroke: currentColor;
  stroke-width: 3;
  stroke-linecap: round;
  stroke-linejoin: round;
}
</style>
