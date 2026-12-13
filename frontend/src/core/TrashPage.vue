<script setup>
import { onMounted, ref } from 'vue'
import { request } from './api'

const TRASH = '/api/v1/trash'

const items = ref([])
const loaded = ref(false)
const error = ref('')
const message = ref('')
const busy = ref(false)

async function load() {
  try {
    items.value = await request('GET', TRASH)
    loaded.value = true
    error.value = ''
  } catch (problem) {
    error.value = problem.message
  }
}

async function restore(item) {
  busy.value = true
  message.value = ''
  try {
    await request('POST', `${TRASH}/${item.module}/${item.kind}/${item.id}/restore`)
    message.value = `Restored “${item.title}”.`
  } catch (problem) {
    error.value = problem.message
    return
  } finally {
    busy.value = false
  }
  await load()
}

// The server's times are UTC without a zone mark.
function day(utc) {
  return new Date(`${utc}Z`).toLocaleDateString(undefined, { month: 'long', day: 'numeric' })
}

function left(days) {
  if (days === 0) return 'removed for good today'
  return `removed for good in ${days} ${days === 1 ? 'day' : 'days'}`
}

onMounted(load)
</script>

<template>
  <main>
    <h1>Trash</h1>
    <p class="muted">Anything you remove stays here for 30 days.</p>

    <p v-if="error" class="error" role="alert">
      {{ error }} <button class="retry" @click="load">Try again</button>
    </p>
    <p role="status" class="muted">{{ message }}</p>
    <p v-if="!loaded && !error">Loading…</p>
    <p v-else-if="loaded && !items.length" class="empty head">The trash is empty.</p>

    <ul v-if="items.length">
      <li v-for="item in items" :key="`${item.module}-${item.kind}-${item.id}`">
        <div class="body">
          <span class="title head">{{ item.title }}</span>
          <span class="muted">
            {{ item.detail }}. Removed {{ day(item.deleted_at) }}, {{ left(item.days_left) }}.
          </span>
        </div>
        <button class="pill" :disabled="busy" @click="restore(item)">Restore</button>
      </li>
    </ul>
  </main>
</template>

<style scoped>
main {
  padding: 24px 24px 0;
}

h1 {
  font-size: 28px;
}

.muted {
  margin: 4px 0;
  font-size: 12px;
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
  padding: 12px 16px;
  border-radius: 20px;
  background: var(--surface);
}

.body {
  flex: 1;
  min-width: 0;
  display: grid;
  overflow-wrap: anywhere;
}

.title {
  font-size: 17px;
}

.empty {
  font-size: 28px;
  text-align: center;
  padding: 48px 0;
}

.retry {
  font-weight: 600;
  text-decoration: underline;
}
</style>
