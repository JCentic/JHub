<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { justUnlocked } from '../../core/session'
import { loadXp } from '../../core/xp'
import * as api from './api'
import FreeTime from './FreeTime.vue'
import LevelBar from './LevelBar.vue'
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
// Whether the form should grow in: not when opened with the keyboard.
const animateForm = ref(false)
// The task being finished, so it shows its check while it leaves.
const finishing = ref(null)
// The time bars fill on the first look after signing in.
const grow = justUnlocked.value
justUnlocked.value = false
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

async function finish(task) {
  finishing.value = task.id
  await change(
    () => api.finishTask(task.id),
    `Finished “${task.title}”. Nice.`,
    () => api.reopenTask(task.id),
  )
  finishing.value = null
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

function add(withMouse) {
  added.value = null
  animateForm.value = withMouse
  adding.value = true
}

// N opens the form from anywhere on the list.
function shortcut(event) {
  if (event.key.toLowerCase() !== 'n' || event.ctrlKey || event.metaKey || event.altKey) return
  if (event.target instanceof Element && event.target.closest('input, textarea, select')) return
  if (document.querySelector('dialog[open]')) return
  event.preventDefault()
  add(false)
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
  window.addEventListener('keydown', shortcut)
})
onUnmounted(() => {
  clearInterval(timer)
  window.removeEventListener('focus', load)
  window.removeEventListener('keydown', shortcut)
})
</script>

<template>
  <main>
    <header>
      <div>
        <h1>To-do list</h1>
        <p class="sub">{{ today }}. <FreeTime @changed="load" /></p>
      </div>
      <button class="pill pill-primary" title="Press N" @click="add(true)">
        Add a task <kbd aria-hidden="true">N</kbd>
      </button>
    </header>

    <LevelBar />

    <nav aria-label="Which tasks">
      <RouterLink :to="{ name: 'tasks' }" class="pill">All</RouterLink>
      <RouterLink :to="{ name: 'today' }" class="pill">Today</RouterLink>
    </nav>

    <p v-if="error" class="error" role="alert">
      {{ error }} <button class="link" @click="load">Try again</button>
    </p>
    <p v-if="!loaded && !error">Loading…</p>
    <p v-else-if="loaded && !next" class="empty head">{{ emptyText }}</p>

    <template v-if="next">
      <Transition name="swap" mode="out-in">
        <NextTask
          :key="next.id"
          :task="next"
          :grow="grow"
          :done="finishing === next.id"
          @finish="finish"
          @open="open"
          @pin="togglePin"
          @drop="drop"
        />
      </Transition>

      <h2 v-if="rest.length">Next in line</h2>
      <TransitionGroup tag="ul" name="rows">
        <TaskRow
          v-for="task in rest"
          :key="task.id"
          :task="task"
          :grow="grow"
          :done="finishing === task.id"
          :can-move-up="placeInPins(task) > 0"
          @finish="finish"
          @open="open"
          @pin="togglePin"
          @up="moveUp"
          @drop="drop"
        />
      </TransitionGroup>
    </template>

    <TaskForm
      v-if="adding"
      :task="added"
      :save="save"
      :animate="animateForm"
      @close="adding = false"
    />

    <div class="notice" role="status">
      <Transition name="toast">
        <div v-if="notice" class="notice-box">
          <span>{{ notice.text }}</span>
          <button class="link" @click="undo">Undo</button>
          <button class="link" @click="notice = null">Close</button>
        </div>
      </Transition>
    </div>
  </main>
</template>

<style scoped>
main {
  padding: 24px 24px 0;
}

header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

h1 {
  font-size: 28px;
}

.sub {
  margin: 4px 0 0;
  font-size: 12px;
  color: var(--muted);
}

kbd {
  margin-left: 8px;
  padding: 0 6px;
  border-radius: 6px;
  background: rgb(0 0 0 / 25%);
  font: 12px var(--font-body);
}

nav {
  display: flex;
  gap: 8px;
  margin: 16px 0;
}

nav a {
  color: var(--muted);
  text-decoration: none;
}

nav a.router-link-exact-active {
  color: var(--text);
}

nav a:not(.router-link-exact-active) {
  background: none;
}

h2 {
  font-size: 17px;
  margin: 16px 0 8px;
}

ul {
  position: relative;
  display: grid;
  gap: 4px;
  margin: 0 -12px;
  padding: 0;
  list-style: none;
}

.empty {
  font-size: 28px;
  text-align: center;
  padding: 48px 0;
}

/* Rows glide when pinned or reordered, and slide away when finished. */
.rows-move {
  transition: transform 0.25s cubic-bezier(0.77, 0, 0.175, 1);
}

.rows-enter-active {
  transition: opacity 0.2s ease-out;
}

.rows-leave-active {
  position: absolute;
  width: 100%;
  transition:
    opacity 0.2s ease-out 0.15s,
    transform 0.2s cubic-bezier(0.23, 1, 0.32, 1) 0.15s;
}

.rows-enter-from {
  opacity: 0;
}

.rows-leave-to {
  opacity: 0;
  transform: translateX(32px);
}

.swap-enter-active,
.swap-leave-active {
  transition: opacity 0.15s ease-out;
}

.swap-enter-from,
.swap-leave-to {
  opacity: 0;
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

.toast-enter-active,
.toast-leave-active {
  transition:
    opacity 0.2s ease-out,
    transform 0.2s cubic-bezier(0.23, 1, 0.32, 1);
}

.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateY(16px);
}

.link {
  font-weight: 600;
  text-decoration: underline;
}
</style>
