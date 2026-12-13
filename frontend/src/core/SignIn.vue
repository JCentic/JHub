<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { request } from './api'
import { setToken } from './session'

const AUTH = '/api/v1/auth'
const router = useRouter()

// null until the server says whether a PIN exists.
const isSetUp = ref(null)
const pin = ref('')
const repeat = ref('')
const error = ref('')
const busy = ref(false)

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
    // Opening JHub starts at the tools.
    await router.replace('/')
    setToken(reply.token)
  } catch (problem) {
    error.value = problem.message
    pin.value = ''
    repeat.value = ''
  } finally {
    busy.value = false
  }
}

onMounted(checkStatus)
</script>

<template>
  <main class="sign-in">
    <h1>JCentic Hub</h1>

    <form v-if="isSetUp !== null" @submit.prevent="submit">
      <p>{{ isSetUp ? 'Enter your PIN.' : 'Choose a PIN with at least 6 characters.' }}</p>
      <label>
        PIN
        <input
          v-model="pin"
          type="password"
          required
          :minlength="isSetUp ? 1 : 6"
          maxlength="128"
          :autocomplete="isSetUp ? 'current-password' : 'new-password'"
          autofocus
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
  font-size: 38px;
}

form {
  display: grid;
  gap: 16px;
}

p {
  margin: 0;
}
</style>
