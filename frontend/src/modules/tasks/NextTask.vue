<!-- The task to do now. -->
<script setup>
import { xpGain } from '../../core/xp'
import { allowDrop, draggedId, startDrag } from './drag'
import { reason, reasonColor } from './format'
import TimeBar from './TimeBar.vue'

const props = defineProps({
  task: { type: Object, required: true },
  grow: { type: Boolean, default: false },
  // Being finished: the button shows the check.
  done: { type: Boolean, default: false },
})
const emit = defineEmits(['finish', 'open', 'pin', 'drop'])

function dropped(event) {
  const id = draggedId(event)
  if (id !== null) emit('drop', id, props.task)
}
</script>

<template>
  <section
    aria-label="Do this now"
    draggable="true"
    @dragstart="startDrag($event, task)"
    @dragover="allowDrop"
    @drop="dropped"
  >
    <div class="label" :style="{ color: reasonColor(task) }">Do this now</div>
    <button class="title head" :title="`Open ${task.title}`" @click="$emit('open', task)">
      {{ task.title }}
    </button>
    <TimeBar :task="task" :grow="grow" big />
    <p :style="{ color: reasonColor(task) }">{{ reason(task) }}</p>
    <div class="actions">
      <button class="pill pill-primary" :disabled="done" @click="$emit('finish', task)">
        <template v-if="done">Done ✓</template>
        <template v-else>
          Finish it<template v-if="xpGain(task.xp)">, +{{ xpGain(task.xp) }} XP</template>
        </template>
      </button>
      <button class="pill" @click="$emit('open', task)">Open</button>
      <button class="pill" @click="$emit('pin', task)">
        {{ task.pinned_position !== null ? 'Unpin' : 'Pin' }}
      </button>
    </div>
  </section>
</template>

<style scoped>
section {
  display: grid;
  gap: 8px;
  padding: 8px 0 16px;
}

.label {
  font-size: 12px;
  font-weight: 600;
}

.title {
  text-align: left;
  font-size: 38px;
  line-height: 1.1;
  overflow-wrap: anywhere;
}

p {
  margin: 0;
}

.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}
</style>
