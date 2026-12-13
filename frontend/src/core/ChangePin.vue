<!-- Change the PIN you sign in with. -->
<script setup>
import { reactive, ref, useTemplateRef } from 'vue'
import { request } from './api'

const dialog = useTemplateRef('dialog')
const form = reactive({ current: '', next: '', again: '' })
const error = ref('')
const done = ref('')
const busy = ref(false)

function open() {
  Object.assign(form, { current: '', next: '', again: '' })
  error.value = ''
  done.value = ''
  dialog.value.showModal()
}

async function save() {
  if (form.next !== form.again) {
    error.value = 'The two new PINs are not the same.'
    return
  }
  busy.value = true
  error.value = ''
  try {
    await request('POST', '/api/v1/auth/change-pin', {
      current_pin: form.current,
      new_pin: form.next,
    })
    dialog.value.close()
    done.value = 'PIN changed.'
  } catch (problem) {
    error.value = problem.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="row">
    <span>Asked each time you open JCentic Hub.</span>
    <button class="pill" @click="open">Change PIN</button>
  </div>
  <p class="done" role="status">{{ done }}</p>

  <dialog ref="dialog" aria-labelledby="change-pin-title">
    <form @submit.prevent="save">
      <h2 id="change-pin-title">Change PIN</h2>
      <label>
        Current PIN
        <input v-model="form.current" type="password" autocomplete="current-password" required />
      </label>
      <label>
        New PIN (at least 6 characters)
        <input
          v-model="form.next"
          type="password"
          autocomplete="new-password"
          minlength="6"
          maxlength="128"
          required
        />
      </label>
      <label>
        New PIN again
        <input v-model="form.again" type="password" autocomplete="new-password" required />
      </label>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <div class="actions">
        <button type="button" class="pill" @click="dialog.close()">Cancel</button>
        <button class="pill pill-primary" :disabled="busy">Save</button>
      </div>
    </form>
  </dialog>
</template>

<style scoped>
.row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 16px;
}

.done {
  margin: 0;
  font-size: 12px;
  color: var(--success);
}

form {
  display: grid;
  gap: 12px;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
</style>
