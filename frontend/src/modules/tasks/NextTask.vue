<script setup>
import { computed } from 'vue'
import { xpGain } from '../../core/xp'
import { allowDrop, draggedId, startDrag } from './drag'
import { keyFigure, reason } from './format'

const props = defineProps({ task: { type: Object, required: true } })
const emit = defineEmits(['finish', 'edit', 'pin', 'drop'])

function dropped(event) {
  const id = draggedId(event)
  if (id !== null) emit('drop', id, props.task)
}

const figure = computed(() => keyFigure(props.task))
</script>

<template>
  <section
    class="next"
    aria-label="Do this now"
    draggable="true"
    @dragstart="startDrag($event, task)"
    @dragover="allowDrop"
    @drop="dropped"
  >
    <div class="text">
      <div>Do this now</div>
      <button class="title head" :title="`Edit ${task.title}`" @click="$emit('edit', task)">
        {{ task.title }}
      </button>
      <p>{{ reason(task) }}</p>
      <button class="pill finish" @click="$emit('finish', task)">
        Finish it<template v-if="xpGain(task.xp)">, +{{ xpGain(task.xp) }} XP</template>
      </button>
      <button class="pill pin" @click="$emit('pin', task)">
        {{ task.pinned_position !== null ? 'Unpin' : 'Pin' }}
      </button>
    </div>
    <div class="figure">
      <span class="big head">{{ figure.big }}</span>
      <span class="small">{{ figure.small }}</span>
    </div>
  </section>
</template>

<style scoped>
.next {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 24px;
  border-radius: 28px;
  background: var(--accent);
  color: #fff;
}

.text {
  min-width: 0;
}

.title {
  display: block;
  text-align: left;
  font-size: 38px;
  line-height: 1.1;
  overflow-wrap: anywhere;
}

p {
  margin: 4px 0 16px;
}

.finish {
  background: #fff;
  color: #12307a;
}

.pin {
  margin-left: 8px;
  background: rgb(0 0 0 / 25%);
  color: #fff;
}

.next :focus-visible {
  outline-color: #fff;
}

.figure {
  width: 128px;
  height: 128px;
  flex: none;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border: 12px solid #fff;
  border-radius: 50%;
}

.big {
  font-size: 28px;
  line-height: 1;
}

.small {
  font-size: 12px;
}
</style>
