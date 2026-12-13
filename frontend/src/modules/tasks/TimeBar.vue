<!-- How much of the free time a task needs. -->
<script setup>
import { computed } from 'vue'
import { hours } from './format'

const props = defineProps({
  task: { type: Object, required: true },
  // The wider one, for the task to do now.
  big: { type: Boolean, default: false },
  // Fills from empty when it appears.
  grow: { type: Boolean, default: false },
})

const bar = computed(() => {
  const { needed_hours: needed, free_hours: free, group, due_date } = props.task
  if (group === 'overdue') {
    return { share: 1, color: 'var(--danger)', text: props.big ? '' : 'Overdue' }
  }
  if (free !== null) {
    const short = needed - free
    const over = short > 0
    let text = `${hours(needed)} of ${hours(free)}`
    if (props.big) {
      text = `Needs ${hours(needed)}, you have ${hours(free)}`
      if (over) text += `. ${hours(short)} short`
    }
    return {
      share: free ? Math.min(needed / free, 1) : 1,
      color: over ? 'var(--warning)' : 'var(--accent)',
      text,
    }
  }
  // Due today, or no date: there is nothing to compare with.
  return { share: null, text: due_date ? `Needs ${hours(needed)}` : 'No deadline' }
})
</script>

<template>
  <div class="time" :class="{ big }">
    <div v-if="bar.share !== null" class="track" aria-hidden="true">
      <div
        class="fill"
        :class="{ grow }"
        :style="{ width: `${bar.share * 100}%`, background: bar.color }"
      ></div>
    </div>
    <span v-if="bar.text" class="text">{{ bar.text }}</span>
  </div>
</template>

<style scoped>
.time {
  display: grid;
  gap: 4px;
}

.track {
  height: 6px;
  overflow: hidden;
  border-radius: 999px;
  background: var(--track);
}

.big .track {
  height: 16px;
}

.fill {
  height: 100%;
  border-radius: 999px;
  transform-origin: left;
}

.grow {
  animation: fill 0.3s cubic-bezier(0.23, 1, 0.32, 1) both;
}

.text {
  font-size: 12px;
  color: var(--muted);
}

@keyframes fill {
  from {
    transform: scaleX(0);
  }
}
</style>
