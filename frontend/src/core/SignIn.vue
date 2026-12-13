<script setup>
import { nextTick, onMounted, ref, useTemplateRef } from 'vue'
import { useRouter } from 'vue-router'
import { request } from './api'
import { covered, enter } from './preloader'
import { setToken } from './session'
import WordMark from './WordMark.vue'

const AUTH = '/api/v1/auth'
const router = useRouter()

// null until the server says whether a PIN exists.
const isSetUp = ref(null)
const pin = ref('')
const repeat = ref('')
const error = ref('')
const busy = ref(false)
const input = useTemplateRef('input')
// Behind the loader, wait for the curtains to start parting.
const start = covered.value ? 0.45 : 0

async function checkStatus() {
  error.value = ''
  try {
    isSetUp.value = (await request('GET', `${AUTH}/status`)).set_up
  } catch (problem) {
    error.value = problem.message
  }
}

async function submit() {
  error.value = ''
  if (!isSetUp.value && pin.value !== repeat.value) {
    error.value = 'The two PINs are different. Type them again.'
    return
  }
  busy.value = true
  try {
    const path = isSetUp.value ? 'login' : 'setup'
    const reply = await request('POST', `${AUTH}/${path}`, { pin: pin.value })
    // Opening JHub starts at the tools, behind the doors.
    await enter(async () => {
      await router.replace('/')
      setToken(reply.token)
    })
  } catch (problem) {
    error.value = problem.message
    pin.value = ''
    repeat.value = ''
  } finally {
    busy.value = false
  }
}

onMounted(async () => {
  await checkStatus()
  // Ready to type, even while the opening is still covering the screen.
  await nextTick()
  input.value?.focus()
})
</script>

<template>
  <main class="sign-in" :class="{ waiting: covered }" :style="{ '--start': `${start}s` }">
    <h1><WordMark :delay="start" /></h1>

    <form v-if="isSetUp !== null" @submit.prevent="submit">
      <p>{{ isSetUp ? 'Enter your PIN.' : 'Choose a PIN with at least 6 characters.' }}</p>
      <label>
        PIN
        <input
          ref="input"
          v-model="pin"
          type="password"
          required
          :minlength="isSetUp ? 1 : 6"
          maxlength="128"
          :autocomplete="isSetUp ? 'current-password' : 'new-password'"
        />
      </label>
      <label v-if="!isSetUp">
        PIN again
        <input v-model="repeat" type="password" required maxlength="128" />
      </label>
      <button class="pill pill-primary" :disabled="busy">
        {{ isSetUp ? 'Sign in' : 'Set PIN' }}
      </button>
    </form>

    <p v-else-if="!error">Loading…</p>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <button v-if="error && isSetUp === null" class="pill" @click="checkStatus">Try again</button>
  </main>
</template>

<style scoped>
.sign-in {
  max-width: 320px;
  margin: 0 auto;
  padding: 96px 16px;
  display: grid;
  gap: 16px;
  text-align: center;
}

h1 {
  /* Small enough to stay on one line in the narrow column. */
  font-size: 44px;
}

/* The PIN box and button follow the name. */
form > * {
  animation: arrive 0.6s cubic-bezier(0.16, 1, 0.3, 1) both;
  animation-delay: calc(var(--start) + 0.25s);
}

form > *:nth-child(2) {
  animation-delay: calc(var(--start) + 0.33s);
}

form > *:nth-child(3) {
  animation-delay: calc(var(--start) + 0.41s);
}

form > *:nth-child(4) {
  animation-delay: calc(var(--start) + 0.49s);
}

.waiting :deep(*) {
  animation-play-state: paused !important;
}

@keyframes arrive {
  from {
    opacity: 0;
    transform: translateY(24px);
  }
}

form {
  display: grid;
  gap: 16px;
}

p {
  margin: 0;
}
</style>
