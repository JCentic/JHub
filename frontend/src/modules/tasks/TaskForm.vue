<script setup>
import { onMounted, reactive, ref, useTemplateRef } from 'vue'
import TaskFiles from './TaskFiles.vue'

const props = defineProps({
  // null when adding a new task
  task: { type: Object, default: null },
  save: { type: Function, required: true },
  // Off when opened with the keyboard, which should feel instant.
  animate: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'remove'])

const estimate = props.task?.estimate_minutes ?? 0
const form = reactive({
  title: props.task?.title ?? '',
  due_date: props.task?.due_date ?? '',
  due_time: props.task?.due_time?.slice(0, 5) ?? '',
  difficulty: props.task?.difficulty ?? 'medium',
  hours: estimate ? Math.floor(estimate / 60) : '',
  minutes: estimate ? estimate % 60 : '',
  tag: props.task?.tag ?? '',
  description: props.task?.description ?? '',
})
// Files chosen before the task exists.
const pending = ref([])
const error = ref('')
const busy = ref(false)
const dialog = useTemplateRef('dialog')

async function submit() {
  busy.value = true
  error.value = ''
  const total = Number(form.hours || 0) * 60 + Number(form.minutes || 0)
  try {
    const data = {
      title: form.title,
      difficulty: form.difficulty,
      description: form.description,
      estimate_minutes: total || null,
      tag: form.tag.trim() || null,
      due_date: form.due_date || null,
      due_time: form.due_date && form.due_time ? form.due_time : null,
    }
    await props.save(data, pending.value)
    emit('close')
  } catch (problem) {
    error.value = problem.message
  } finally {
    busy.value = false
  }
}

onMounted(() => dialog.value.showModal())
</script>

<template>
  <dialog
    ref="dialog"
    :class="{ appear: animate }"
    aria-labelledby="form-title"
    @close="emit('close')"
  >
    <form @submit.prevent="submit">
      <h2 id="form-title">{{ task ? 'Edit task' : 'New task' }}</h2>
      <label>
        Title
        <input v-model="form.title" required maxlength="200" autofocus />
      </label>
      <div class="pair">
        <label>
          Due date
          <input v-model="form.due_date" type="date" />
        </label>
        <label>
          Due time (optional)
          <input v-model="form.due_time" type="time" :disabled="!form.due_date" />
        </label>
      </div>
      <label>
        Difficulty
        <select v-model="form.difficulty">
          <option value="easy">Easy</option>
          <option value="medium">Medium</option>
          <option value="hard">Hard</option>
        </select>
      </label>
      <fieldset aria-describedby="time-hint">
        <legend>How long will it take?</legend>
        <p id="time-hint">Your work time, not the deadline. Left blank, it counts as 1 hour.</p>
        <div class="pair">
          <label>
            Hours
            <input v-model="form.hours" type="number" min="0" max="999" />
          </label>
          <label>
            Minutes
            <input v-model="form.minutes" type="number" min="0" max="59" />
          </label>
        </div>
      </fieldset>
      <label>
        Tag
        <input v-model="form.tag" maxlength="50" />
      </label>
      <label>
        Description
        <textarea v-model="form.description" rows="3" maxlength="10000"></textarea>
      </label>
      <TaskFiles v-model:pending="pending" :task-id="task?.id ?? null" />
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <div class="actions">
        <button v-if="task" type="button" class="delete" @click="emit('remove', task)">
          Delete
        </button>
        <button type="button" class="pill" @click="emit('close')">Cancel</button>
        <button class="pill pill-primary" :disabled="busy">
          {{ task ? 'Save' : 'Add task' }}
        </button>
      </div>
    </form>
  </dialog>
</template>

<style scoped>
.appear[open] {
  animation: appear 0.2s cubic-bezier(0.23, 1, 0.32, 1);
}

@keyframes appear {
  from {
    opacity: 0;
    transform: scale(0.96);
  }
}

form {
  display: grid;
  gap: 12px;
}

fieldset {
  margin: 0;
  padding: 0;
  border: 0;
}

legend {
  padding: 0;
  font-weight: 600;
}

fieldset p {
  margin: 0 0 8px;
  font-size: 12px;
  color: var(--muted);
}

.pair {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.delete {
  margin-right: auto;
  color: var(--danger);
}
</style>
