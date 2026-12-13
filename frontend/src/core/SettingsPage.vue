<!-- Your pictures, each tool's settings, reminders and your PIN. -->
<script setup>
import { ref } from 'vue'
import ChangePin from './ChangePin.vue'
import { changePicture, loadPictures, pictures } from './profile'
import ReminderStatus from './ReminderStatus.vue'

defineProps({
  // A tool with settings gives a `settings` component.
  tools: { type: Array, required: true },
})

const SLOTS = [
  { slot: 'picture', label: 'Your picture' },
  { slot: 'cover', label: 'Wallpaper' },
]
const error = ref('')
const saving = ref(false)

async function choose(slot, event) {
  const input = event.target
  const file = input.files[0]
  // Cleared, so choosing the same file again still counts as a change.
  input.value = ''
  if (!file) return
  error.value = ''
  saving.value = true
  try {
    await changePicture(slot, file)
  } catch (problem) {
    error.value = problem.message
  } finally {
    saving.value = false
  }
}

loadPictures().catch((problem) => (error.value = problem.message))
</script>

<template>
  <main>
    <h1>Settings</h1>

    <section>
      <h2>Pictures</h2>
      <div v-for="{ slot, label } in SLOTS" :key="slot" class="row">
        <img v-if="pictures[slot]" :src="pictures[slot]" alt="" :class="slot" />
        <span v-else :class="['empty', slot]"></span>
        <span class="name">{{ label }}</span>
        <label class="pill">
          Change
          <input
            class="file"
            type="file"
            accept="image/png,image/jpeg,image/webp,image/gif"
            :aria-label="`Change ${label.toLowerCase()}`"
            :disabled="saving"
            @change="choose(slot, $event)"
          />
        </label>
      </div>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
    </section>

    <template v-for="tool in tools" :key="tool.to">
      <section v-if="tool.settings">
        <h2>{{ tool.name }}</h2>
        <component :is="tool.settings" />
      </section>
    </template>

    <section>
      <h2>Reminders</h2>
      <ReminderStatus />
    </section>

    <section>
      <h2>PIN</h2>
      <ChangePin />
    </section>
  </main>
</template>

<style scoped>
main {
  padding: 24px 24px 0;
}

h1 {
  font-size: 28px;
}

h2 {
  font-size: 17px;
  margin-bottom: 12px;
}

section {
  margin-top: 16px;
  padding: 16px;
  border-radius: 20px;
  background: var(--surface);
}

.row {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-top: 8px;
}

img,
.empty {
  flex: none;
  width: 48px;
  height: 48px;
  object-fit: cover;
  border-radius: 50%;
  background: var(--track);
}

.cover {
  width: 80px;
  border-radius: 14px;
}

.name {
  flex: 1;
}

label {
  display: block;
  font-size: 15px;
  color: var(--text);
  cursor: pointer;
}

/* Hidden from view but still reachable with the keyboard. */
.file {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  opacity: 0;
}

label:has(.file:focus-visible) {
  outline: 3px solid var(--success);
  outline-offset: 2px;
}
</style>
