<script setup>
import { xpGain } from '../../core/xp'
import { allowDrop, draggedId, startDrag } from './drag'
import { reason, reasonColor } from './format'
import PinButton from './PinButton.vue'
import TimeBar from './TimeBar.vue'

const props = defineProps({
  task: { type: Object, required: true },
  // Pinned tasks below the first can also be moved up without dragging.
  canMoveUp: { type: Boolean, default: false },
  grow: { type: Boolean, default: false },
  // Being finished: the circle shows the check.
  done: { type: Boolean, default: false },
})
const emit = defineEmits(['finish', 'open', 'pin', 'up', 'drop'])

function dropped(event) {
  const id = draggedId(event)
  if (id !== null) emit('drop', id, props.task)
}
</script>

<template>
  <li draggable="true" @dragstart="startDrag($event, task)" @dragover="allowDrop" @drop="dropped">
    <button class="body" :title="`Open ${task.title}`" @click="$emit('open', task)">
      <span class="title head">{{ task.title }}</span>
      <span class="why" :style="{ color: reasonColor(task) }">{{ reason(task) }}</span>
    </button>
    <TimeBar :task="task" :grow="grow" />
    <span class="worth head">
      <template v-if="xpGain(task.xp)">+{{ xpGain(task.xp) }} XP</template>
    </span>
    <div class="order">
      <button
        v-if="canMoveUp"
        class="up"
        :aria-label="`Move ${task.title} up`"
        @click="$emit('up', task)"
      >
        ↑
      </button>
      <PinButton :task="task" @click="$emit('pin', task)" />
    </div>
    <button
      class="check"
      :class="{ done }"
      :aria-label="`Finish ${task.title}`"
      :disabled="done"
      @click="$emit('finish', task)"
    >
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M5 13l4 4L19 7" />
      </svg>
    </button>
  </li>
</template>

<style scoped>
li {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 144px 56px auto 40px;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 20px;
}

li:hover,
li:focus-within {
  background: var(--surface);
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

.order {
  display: flex;
  align-items: center;
}

.up {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  color: var(--muted);
}

.up:hover {
  background: var(--track);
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

.check.done {
  border-color: var(--success);
  background: var(--success);
  color: var(--bg);
  opacity: 1;
}

.check path {
  stroke-dasharray: 24;
}

.check.done path {
  animation: draw 0.15s ease-out both;
}

@keyframes draw {
  from {
    stroke-dashoffset: 24;
  }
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
