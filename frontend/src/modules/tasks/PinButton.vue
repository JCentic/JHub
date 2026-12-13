<script setup>
defineProps({ task: { type: Object, required: true } })
</script>

<template>
  <button
    type="button"
    class="pin"
    :class="{ on: task.pinned_position !== null }"
    :aria-label="`Pin ${task.title}`"
    :aria-pressed="task.pinned_position !== null"
    :title="task.pinned_position !== null ? 'Unpin' : 'Pin to the top'"
  >
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M9 4h6l-1 6 3 3H7l3-3zM12 13v7" />
    </svg>
  </button>
</template>

<style scoped>
.pin {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  color: var(--muted);
}

.pin:hover {
  background: var(--track);
}

.pin.on {
  color: var(--warning);
}

svg {
  width: 20px;
  height: 20px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.on svg path {
  fill: currentColor;
}
</style>
