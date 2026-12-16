<!-- A countdown: it fills over the last day before the deadline, like the alarms. -->
<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { countdown } from './countdown'

const props = defineProps({
  task: { type: Object, required: true },
  // The wider one, for the task to do now.
  big: { type: Boolean, default: false },
  // Fills from empty when it appears.
  grow: { type: Boolean, default: false },
})

const now = ref(new Date())
let timer
onMounted(() => {
  timer = setInterval(() => (now.value = new Date()), 30_000)
})
onUnmounted(() => clearInterval(timer))

const bar = computed(() => countdown(props.task, now.value))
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
    <span class="text">{{ bar.text }}</span>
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
