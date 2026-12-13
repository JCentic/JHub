<!-- Your level. It belongs to the to-do tool: finishing tasks is what earns XP. -->
<script setup>
import { computed } from 'vue'
import { loadPictures, pictures } from '../../core/profile'
import { xp } from '../../core/xp'

const percent = computed(() => (xp.value ? (xp.value.into_level / xp.value.level_size) * 100 : 0))
const toGo = computed(() => {
  const { left_today, level, level_size, into_level } = xp.value
  if (!left_today) return "Today's XP limit reached"
  return `${level_size - into_level} XP to level ${level + 1}`
})

loadPictures().catch(() => {})
</script>

<template>
  <div v-if="xp" class="level">
    <img v-if="pictures.picture" :src="pictures.picture" alt="" />
    <span v-else class="initials head" aria-hidden="true">JH</span>
    <span class="head">Level {{ xp.level }}</span>
    <div
      class="bar"
      role="progressbar"
      aria-label="XP to the next level"
      aria-valuemin="0"
      :aria-valuemax="xp.level_size"
      :aria-valuenow="xp.into_level"
    >
      <div :style="{ width: `${percent}%` }"></div>
    </div>
    <span class="small">{{ toGo }}</span>
  </div>
</template>

<style scoped>
.level {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 16px;
}

img,
.initials {
  width: 40px;
  height: 40px;
  flex: none;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 3px solid var(--success);
  border-radius: 50%;
  object-fit: cover;
  background: var(--accent);
  color: #fff;
  font-size: 12px;
}

.bar {
  flex: 1;
  height: 10px;
  overflow: hidden;
  border-radius: 999px;
  background: var(--track);
}

.bar div {
  height: 100%;
  border-radius: 999px;
  background: var(--success);
  transition: width 0.7s cubic-bezier(0.3, 1.4, 0.5, 1);
}

.small {
  font-size: 12px;
  color: var(--muted);
}
</style>
