<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { loadXp } from '../../core/xp'
import * as api from './api'
import NextTask from './NextTask.vue'
import { notice } from './notice'
import { saveTask } from './save'
import TaskForm from './TaskForm.vue'
import TaskRow from './TaskRow.vue'

const props = defineProps({
  // The Today view lists only what cannot wait.
  todayOnly: { type: Boolean, default: false },
})

const URGENT = ['pinned', 'overdue', 'due_today']

const tasks = ref([])
const loaded = ref(false)
const error = ref('')
const adding = ref(false)
// The task just made, if its files still have to be added.
const added = ref(null)
const router = useRouter()
const open = (task) => router.push({ name: 'task', params: { id: task.id } })

const shown = computed(() =>
  props.todayOnly
    ? tasks.value.filter((task) => URGENT.includes(task.group) || task.warning)
    : tasks.value,
)
const next = computed(() => shown.value[0])
const rest = computed(() => shown.value.slice(1))
const pinned = computed(() => tasks.value.filter((task) => task.group === 'pinned'))
const emptyText = computed(() =>
  tasks.value.length ? 'Nothing urgent. Go play.' : 'All clear. Go play.',
)
const placeInPins = (task) => pinned.value.findIndex((other) => other.id === task.id)
const today = new Date().toLocaleDateString(undefined, {
  weekday: 'long',
  month: 'long',
  day: 'numeric',
})

async function load() {
  // Finishing and undoing change XP, so it is read again with the list.
  loadXp()
  try {
    tasks.value = await api.listTasks()
    loaded.value = true
    error.value = ''
  } catch (problem) {
    error.value = problem.message
  }
}

async function change(action, text, undo) {
  try {
    await action()
    notice.value = { text, undo }
  } catch (problem) {
    error.value = problem.message
    return
  }
  await load()
}

async function reorder(action) {
  try {
    await action()
  } catch (problem) {
    error.value = problem.message
    return
  }
  await load()
}

function togglePin(task) {
  reorder(() => (task.pinned_position === null ? api.pinTask(task.id) : api.unpinTask(task.id)))
}

function moveUp(task) {
  reorder(() => api.pinTask(task.id, placeInPins(task) - 1))
}

// Dropped on a pinned task it takes that place, otherwise it joins the end.
function drop(id, target) {
  if (id === target.id) return
  const place = placeInPins(target)
  reorder(() => api.pinTask(id, place === -1 ? null : place))
}

function finish(task) {
  change(
    () => api.finishTask(task.id),
    `Finished “${task.title}”. Nice.`,
    () => api.reopenTask(task.id),
  )
}

async function undo() {
  const action = notice.value.undo
  notice.value = null
  try {
    await action()
  } catch (problem) {
    error.value = problem.message
    return
  }
  await load()
}

function add() {
  added.value = null
  adding.value = true
}

async function save(data, newFiles) {
  try {
    await saveTask(added.value, data, newFiles, (task) => (added.value = task))
  } finally {
    await load()
  }
}

// The order changes as time passes, so reload now and then.
let timer
onMounted(() => {
  load()
  timer = setInterval(load, 60_000)
  window.addEventListener('focus', load)
})
onUnmounted(() => {
  clearInterval(timer)
  window.removeEventListener('focus', load)
})
</script>

<template>
  <main>
    <div class="top">
      <h1>{{ todayOnly ? 'Today' : today }}</h1>
      <button class="pill pill-primary" @click="add">Add task</button>
    </div>

    <p v-if="error" class="error" role="alert">
      {{ error }} <button class="link" @click="load">Try again</button>
    </p>
    <p v-if="!loaded && !error">Loading…</p>
    <p v-else-if="loaded && !next" class="empty head">{{ emptyText }}</p>

    <template v-if="next">
      <NextTask :task="next" @finish="finish" @open="open" @pin="togglePin" @drop="drop" />

      <template v-if="rest.length">
        <h2>Next in line</h2>
        <ul>
          <TaskRow
            v-for="task in rest"
            :key="task.id"
            :task="task"
            :can-move-up="placeInPins(task) > 0"
            @finish="finish"
            @open="open"
            @pin="togglePin"
            @up="moveUp"
            @drop="drop"
          />
        </ul>
      </template>
    </template>

    <TaskForm v-if="adding" :task="added" :save="save" @close="adding = false" />

    <div class="notice" role="status">
      <div v-if="notice" class="notice-box">
        <span>{{ notice.text }}</span>
        <button class="link" @click="undo">Undo</button>
        <button class="link" @click="notice = null">Close</button>
      </div>
    </div>
  </main>
</template>

<style scoped>
main {
  padding: 24px 24px 0;
}

.top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
}

h1 {
  font-size: 22px;
}

h2 {
  font-size: 22px;
  margin: 24px 0 12px;
}

ul {
  display: grid;
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.empty {
  font-size: 28px;
  text-align: center;
  padding: 48px 0;
}

.notice {
  position: fixed;
  bottom: 24px;
  left: 0;
  right: 0;
  display: flex;
  justify-content: center;
  pointer-events: none;
}

.notice-box {
  display: flex;
  gap: 16px;
  margin: 0 16px;
  padding: 12px 24px;
  border-radius: 999px;
  background: var(--track);
  pointer-events: auto;
}

.link {
  font-weight: 600;
  text-decoration: underline;
}
</style>
