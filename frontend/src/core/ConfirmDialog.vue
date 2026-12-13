<!-- Asks before something is removed. -->
<script setup>
import { onMounted, useTemplateRef } from 'vue'

defineProps({
  title: { type: String, required: true },
  message: { type: String, required: true },
  action: { type: String, required: true },
})
const emit = defineEmits(['confirm', 'cancel'])
const dialog = useTemplateRef('dialog')

onMounted(() => dialog.value.showModal())
</script>

<template>
  <dialog
    ref="dialog"
    aria-labelledby="confirm-title"
    aria-describedby="confirm-message"
    @close="emit('cancel')"
  >
    <h2 id="confirm-title">{{ title }}</h2>
    <p id="confirm-message">{{ message }}</p>
    <div class="actions">
      <button class="pill" autofocus @click="emit('cancel')">Cancel</button>
      <button class="pill confirm" @click="emit('confirm')">{{ action }}</button>
    </div>
  </dialog>
</template>

<style scoped>
h2 {
  overflow-wrap: anywhere;
}

p {
  margin: 8px 0 24px;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.confirm {
  background: var(--danger);
  color: var(--bg);
}
</style>
