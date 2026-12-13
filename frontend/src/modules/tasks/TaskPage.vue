<!-- One task laid out for reading. Changing it happens in the form. -->
<script setup>
import { computed, onMounted, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import ConfirmDialog from '../../core/ConfirmDialog.vue'
import { loadXp, xpGain } from '../../core/xp'
import * as api from './api'
import { downloadFile } from './download'
import { length, when } from './details'
import { reason, reasonColor } from './format'
import { notice } from './notice'
import { saveTask } from './save'
import { size } from './size'
import TaskForm from './TaskForm.vue'

// From the address bar, so it is text.
const props = defineProps({ id: { type: String, required: true } })
const router = useRouter()

const task = ref(null)
const files = ref([])
const loaded = ref(false)
const error = ref('')
const editing = ref(false)
const deleting = ref(false)

const facts = computed(() => {
  const { estimate_minutes, difficulty, tag, xp } = task.value
  return [
    ['Due', when(task.value)],
    ['Time needed', length(estimate_minutes)],
    ['Difficulty', difficulty[0].toUpperCase() + difficulty.slice(1)],
    ['Worth', xpGain(xp) ? `+${xpGain(xp)} XP` : 'No XP left today'],
    ...(tag ? [['Tag', tag]] : []),
  ]
})

async function run(action) {
  error.value = ''
  try {
    await action()
  } catch (problem) {
    error.value = problem.message
  }
}

function load() {
  return run(async () => {
    // Taken from the ranked list, which knows the reason and the XP.
    const found = (await api.listTasks()).find((other) => other.id === Number(props.id))
    task.value = found ?? null
    files.value = found ? await api.listFiles(found.id) : []
    loaded.value = true
  })
}

// Back to the list, which shows what happened and offers to take it back.
function leave(action, text, undo) {
  return run(async () => {
    await action()
    notice.value = { text, undo }
    router.push({ name: 'tasks' })
  })
}

function finish() {
  const { id, title } = task.value
  leave(
    () => api.finishTask(id),
    `Finished “${title}”. Nice.`,
    () => api.reopenTask(id),
  )
}

function remove() {
  const { id, title } = task.value
  deleting.value = false
  editing.value = false
  leave(
    () => api.deleteTask(id),
    `Moved “${title}” to the trash.`,
    () => api.restoreTask(id),
  )
}

async function togglePin() {
  const { id, pinned_position } = task.value
  await run(() => (pinned_position === null ? api.pinTask(id) : api.unpinTask(id)))
  if (!error.value) await load()
}

async function save(data, newFiles) {
  try {
    await saveTask(task.value, data, newFiles, () => {})
  } finally {
    await load()
  }
}

onMounted(() => {
  loadXp()
  load()
})
</script>

<template>
  <main>
    <div class="top">
      <RouterLink :to="{ name: 'tasks' }" class="pill back">← To-do list</RouterLink>
    </div>

    <p v-if="error" class="error" role="alert">
      {{ error }} <button class="link" @click="load">Try again</button>
    </p>
    <p v-if="!loaded && !error">Loading…</p>
    <p v-else-if="loaded && !task">This task isn't open any more.</p>

    <article v-if="task">
      <h1>{{ task.title }}</h1>
      <p class="why" :style="{ color: reasonColor(task) }">{{ reason(task) }}</p>

      <dl>
        <div v-for="[name, value] in facts" :key="name">
          <dt>{{ name }}</dt>
          <dd class="head">{{ value }}</dd>
        </div>
      </dl>

      <section>
        <h2>Description</h2>
        <p v-if="task.description" class="description">{{ task.description }}</p>
        <p v-else class="muted">No description.</p>
      </section>

      <section v-if="files.length">
        <h2>Files</h2>
        <ul>
          <li v-for="file in files" :key="file.id">
            <span class="name">{{ file.name }}</span>
            <span class="muted">{{ size(file.size) }}</span>
            <button
              class="pill"
              :aria-label="`Download ${file.name}`"
              @click="run(() => downloadFile(task.id, file))"
            >
              Download
            </button>
          </li>
        </ul>
      </section>

      <div class="actions">
        <button class="pill pill-primary" @click="finish">Finish it</button>
        <button class="pill" @click="editing = true">Edit</button>
        <button class="pill" @click="togglePin">
          {{ task.pinned_position !== null ? 'Unpin' : 'Pin' }}
        </button>
        <button class="pill delete" @click="deleting = true">Delete</button>
      </div>
    </article>

    <TaskForm
      v-if="editing"
      :task="task"
      :save="save"
      @close="((editing = false), load())"
      @remove="deleting = true"
    />

    <ConfirmDialog
      v-if="deleting"
      :title="`Delete “${task.title}”?`"
      message="It will move to the trash."
      action="Delete"
      @confirm="remove"
      @cancel="deleting = false"
    />
  </main>
</template>

<style scoped>
main {
  max-width: 720px;
  margin: 0 auto;
  padding: 24px 24px 96px;
}

.top {
  display: flex;
  margin-bottom: 24px;
}

.back {
  color: var(--text);
  text-decoration: none;
}

h1 {
  font-size: 38px;
  line-height: 1.1;
  overflow-wrap: anywhere;
}

h2 {
  font-size: 17px;
  margin-bottom: 8px;
}

.why {
  margin: 8px 0 16px;
}

dl {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(128px, 1fr));
  gap: 8px;
  margin: 0;
}

dl div,
section {
  padding: 16px;
  border-radius: 20px;
  background: var(--surface);
}

dt {
  font-size: 12px;
  color: var(--muted);
}

dd {
  margin: 0;
  font-size: 17px;
  overflow-wrap: anywhere;
}

section {
  margin-top: 12px;
}

/* Keeps the line breaks typed into the description. */
.description {
  margin: 0;
  line-height: 1.7;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.muted {
  margin: 0;
  color: var(--muted);
}

ul {
  display: grid;
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}

li {
  display: flex;
  align-items: center;
  gap: 12px;
}

.name {
  flex: 1;
  min-width: 0;
  overflow-wrap: anywhere;
}

.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 24px;
}

.delete {
  margin-left: auto;
  color: var(--danger);
}

.link {
  font-weight: 600;
  text-decoration: underline;
}
</style>
