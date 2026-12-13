<!-- Shows that reminders are running, and lets you try one. -->
<script setup>
import { onMounted, onUnmounted, ref } from 'vue'
import { request } from './api'

const lastRun = ref(null)
const message = ref('')
const busy = ref(false)

async function load() {
  try {
    lastRun.value = (await request('GET', '/api/v1/reminders')).last_run
  } catch {
    // The page above already says when the server can't be reached.
  }
}

async function test() {
  busy.value = true
  message.value = ''
  try {
    await request('POST', '/api/v1/reminders/test')
    message.value = 'Sent. If nothing popped up, check Windows notification settings.'
  } catch (problem) {
    message.value = problem.message
  } finally {
    busy.value = false
  }
}

// The server's local time, so it is shown as it is.
function time(value) {
  return new Date(value).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })
}

let timer
onMounted(() => {
  load()
  timer = setInterval(load, 60_000)
})
onUnmounted(() => clearInterval(timer))
</script>

<template>
  <footer>
    <span>{{
      lastRun ? `Reminders checked at ${time(lastRun)}` : 'Reminders not checked yet'
    }}</span>
    <button class="test" :disabled="busy" @click="test">Send a test notification</button>
    <span role="status">{{ message }}</span>
  </footer>
</template>

<style scoped>
footer {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 12px;
  padding: 32px 24px 0;
  font-size: 12px;
  color: var(--muted);
}

.test {
  text-decoration: underline;
}
</style>
