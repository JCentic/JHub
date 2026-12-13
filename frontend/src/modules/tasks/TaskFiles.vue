<!-- A task's files. On a new task they wait in `pending` until it is saved. -->
<script setup>
import { ref, watch } from 'vue'
import ConfirmDialog from '../../core/ConfirmDialog.vue'
import * as api from './api'

const props = defineProps({
  // null until the task is saved
  taskId: { type: Number, default: null },
})
const pending = defineModel('pending', { type: Array, required: true })

const saved = ref([])
const error = ref('')
const busy = ref(false)
// The file waiting for a yes, and the last one removed.
const removing = ref(null)
const removed = ref(null)

async function run(action) {
  error.value = ''
  busy.value = true
  try {
    await action()
  } catch (problem) {
    error.value = problem.message
  } finally {
    busy.value = false
  }
}

async function load() {
  if (props.taskId) saved.value = await api.listFiles(props.taskId)
}

function choose(event) {
  const input = event.target
  const chosen = [...input.files]
  input.value = ''
  if (!props.taskId) {
    pending.value = [...pending.value, ...chosen]
    return
  }
  run(async () => {
    for (const file of chosen) await api.addFile(props.taskId, file)
  }).then(() => load().catch((problem) => (error.value = problem.message)))
}

function download(file) {
  run(async () => {
    const url = URL.createObjectURL(await api.getFile(props.taskId, file.id))
    const link = document.createElement('a')
    link.href = url
    link.download = file.name
    link.click()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  })
}

function remove() {
  const file = removing.value
  removing.value = null
  run(async () => {
    await api.removeFile(props.taskId, file.id)
    removed.value = file
    await load()
  })
}

function undo() {
  const file = removed.value
  removed.value = null
  run(async () => {
    await api.restoreFile(props.taskId, file.id)
    await load()
  })
}

function dropPending(index) {
  pending.value = pending.value.filter((_, at) => at !== index)
}

function size(bytes) {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

watch(
  () => props.taskId,
  () => run(load),
  { immediate: true },
)
</script>

<template>
  <fieldset aria-describedby="files-hint">
    <legend>Files</legend>
    <p id="files-hint" class="hint">PDF, pictures, Office or text files, up to 20 MB each.</p>

    <ul v-if="saved.length || pending.length">
      <li v-for="file in saved" :key="file.id">
        <button type="button" class="name" :title="`Download ${file.name}`" @click="download(file)">
          {{ file.name }}
        </button>
        <span class="hint">{{ size(file.size) }}</span>
        <button type="button" class="remove" @click="removing = file">Remove</button>
      </li>
      <li v-for="(file, index) in pending" :key="`new-${index}`">
        <span class="name">{{ file.name }}</span>
        <span class="hint">{{ size(file.size) }}, added when you save</span>
        <button type="button" class="remove" @click="dropPending(index)">Remove</button>
      </li>
    </ul>

    <input type="file" multiple aria-label="Add files" :disabled="busy" @change="choose" />

    <p v-if="removed" class="hint" role="status">
      Moved “{{ removed.name }}” to the trash.
      <button type="button" class="undo" @click="undo">Undo</button>
    </p>
    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <Teleport to="body">
      <ConfirmDialog
        v-if="removing"
        :title="`Remove “${removing.name}”?`"
        message="It will move to the trash."
        action="Remove"
        @confirm="remove"
        @cancel="removing = null"
      />
    </Teleport>
  </fieldset>
</template>

<style scoped>
fieldset {
  display: grid;
  gap: 8px;
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

legend {
  padding: 0;
  font-weight: 600;
}

.hint {
  margin: 0;
  font-size: 12px;
  color: var(--muted);
}

ul {
  display: grid;
  gap: 4px;
  margin: 0;
  padding: 0;
  list-style: none;
}

li {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 14px;
  background: var(--bg);
}

.name {
  flex: 1;
  min-width: 0;
  overflow-wrap: anywhere;
  text-align: left;
}

button.name,
.undo {
  text-decoration: underline;
}

.remove {
  color: var(--danger);
}
</style>
