<!-- The free hours the ranking counts on, and a way to change them. -->
<script setup>
import { nextTick, onMounted, reactive, ref, useTemplateRef } from 'vue'
import * as api from './api'
import { hours } from './format'

const emit = defineEmits(['changed'])

const saved = ref(null)
const form = reactive({ weekday: '', weekend: '' })
const open = ref(false)
const error = ref('')
const busy = ref(false)
const dialog = useTemplateRef('dialog')

async function edit() {
  form.weekday = saved.value.free_hours_weekday
  form.weekend = saved.value.free_hours_weekend
  error.value = ''
  open.value = true
  await nextTick()
  dialog.value.showModal()
}

async function submit() {
  busy.value = true
  try {
    saved.value = await api.changeSettings({
      free_hours_weekday: form.weekday,
      free_hours_weekend: form.weekend,
    })
    open.value = false
    emit('changed')
  } catch (problem) {
    error.value = problem.message
  } finally {
    busy.value = false
  }
}

onMounted(async () => {
  try {
    saved.value = await api.getSettings()
  } catch {
    // The list already says when the server can't be reached.
  }
})
</script>

<template>
  <span v-if="saved">
    Free time: {{ hours(saved.free_hours_weekday) }} on weekdays,
    {{ hours(saved.free_hours_weekend) }} at weekends.
    <button class="change" @click="edit">Change</button>
  </span>

  <dialog v-if="open" ref="dialog" aria-labelledby="free-title" @close="open = false">
    <form @submit.prevent="submit">
      <h2 id="free-title">Your free time</h2>
      <p>Hours a day you can spend on tasks. The order of the list uses this.</p>
      <label>
        On a weekday
        <input v-model="form.weekday" type="number" min="0" max="24" step="0.5" required />
      </label>
      <label>
        On a weekend day
        <input v-model="form.weekend" type="number" min="0" max="24" step="0.5" required />
      </label>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <div class="actions">
        <button type="button" class="pill" @click="open = false">Cancel</button>
        <button class="pill pill-primary" :disabled="busy">Save</button>
      </div>
    </form>
  </dialog>
</template>

<style scoped>
.change {
  text-decoration: underline;
}

form {
  display: grid;
  gap: 12px;
}

p {
  margin: 0;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
</style>
