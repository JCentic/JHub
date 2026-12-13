<!-- The home screen widget: the task to do now. -->
<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { from } from '../../core/launch'
import * as api from './api'
import TimeBar from './TimeBar.vue'

const task = ref(null)
const message = ref('Loading…')

onMounted(async () => {
  try {
    task.value = (await api.listTasks())[0] ?? null
    message.value = 'All clear. Go play.'
  } catch (problem) {
    message.value = problem.message
  }
})
</script>

<template>
  <RouterLink to="/tasks" class="widget" @click="from">
    <span class="label">Do this now</span>
    <template v-if="task">
      <span class="title head">{{ task.title }}</span>
      <TimeBar :task="task" />
    </template>
    <span v-else>{{ message }}</span>
  </RouterLink>
</template>

<style scoped>
.widget {
  display: grid;
  align-content: center;
  gap: 4px;
  padding: 16px;
  border-radius: 20px;
  background: var(--surface);
  color: var(--text);
  text-decoration: none;
}

.label {
  font-size: 12px;
  color: var(--muted);
}

.title {
  font-size: 17px;
  overflow-wrap: anywhere;
}
</style>
