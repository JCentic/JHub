<!-- Cover, picture and level. A drawing and initials show until a picture is chosen. -->
<script setup>
import { computed, onUnmounted, ref, watch } from 'vue'
import { changePicture, loadPictures, pictures } from './profile'
import { loadXp, xp } from './xp'

const TYPES = 'image/png,image/jpeg,image/webp,image/gif'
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

const percent = computed(() => (xp.value ? (xp.value.into_level / xp.value.level_size) * 100 : 0))

const progress = computed(() => {
  if (!xp.value) return ''
  const { into_level, level_size, level, left_today } = xp.value
  const rest = left_today
    ? `${level_size - into_level} to level ${level + 1}`
    : "Today's XP limit reached"
  return `${into_level} / ${level_size} XP. ${rest}`
})

// The "+XP" or "Level up!" that pops when XP goes up.
const reward = ref(null)
let timer
watch(xp, (now, before) => {
  if (!now || !before || now.total <= before.total) return
  const levelUp = now.level > before.level
  reward.value = {
    levelUp,
    key: now.total,
    text: levelUp ? `Level up! You are level ${now.level}` : `+${now.total - before.total} XP`,
  }
  clearTimeout(timer)
  timer = setTimeout(() => (reward.value = null), levelUp ? 3000 : 1500)
})

loadXp()
onUnmounted(() => clearTimeout(timer))
</script>

<template>
  <header>
    <div class="cover">
      <img v-if="pictures.cover" :src="pictures.cover" alt="Your cover" />
      <svg v-else viewBox="0 0 640 150" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <rect width="640" height="150" fill="#22306b" />
        <circle cx="520" cy="30" r="90" fill="#3d7bff" />
        <circle cx="520" cy="30" r="52" fill="#7fa8ff" />
        <path d="M0 150 L150 60 L250 120 L360 40 L520 150Z" fill="#121a45" />
      </svg>
      <label class="change-cover">
        Change cover
        <input
          class="file"
          type="file"
          :accept="TYPES"
          :disabled="saving"
          @change="choose('cover', $event)"
        />
      </label>
    </div>
    <div class="profile">
      <div class="avatar">
        <svg class="ring" viewBox="0 0 124 124" aria-hidden="true">
          <circle class="back" cx="62" cy="62" r="56" />
          <circle
            class="fill"
            cx="62"
            cy="62"
            r="56"
            pathLength="100"
            :stroke-dasharray="`${percent} 100`"
            :style="{ opacity: percent ? 1 : 0 }"
          />
        </svg>
        <label class="photo">
          <img v-if="pictures.picture" :src="pictures.picture" alt="Your picture" />
          <span v-else class="initials head" aria-hidden="true">JH</span>
          <span class="hint" aria-hidden="true">Change</span>
          <input
            class="file"
            type="file"
            aria-label="Change your picture"
            :accept="TYPES"
            :disabled="saving"
            @change="choose('picture', $event)"
          />
        </label>
        <span v-if="xp" class="level head">LV {{ xp.level }}</span>
      </div>
      <div class="info">
        <span class="name head">JHub</span>
        <div
          class="bar"
          role="progressbar"
          aria-label="XP to the next level"
          aria-valuemin="0"
          :aria-valuemax="xp?.level_size ?? 500"
          :aria-valuenow="xp?.into_level ?? 0"
        >
          <div :style="{ width: `${percent}%` }"></div>
        </div>
        <span class="progress">{{ progress }}</span>
      </div>
    </div>
    <p v-if="error" class="error message" role="alert">{{ error }}</p>
    <div class="reward-area" role="status">
      <span v-if="reward" :key="reward.key" class="reward head" :class="{ big: reward.levelUp }">
        {{ reward.text }}
      </span>
    </div>
  </header>
</template>

<style scoped>
.cover {
  position: relative;
  height: 150px;
  overflow: hidden;
  border-radius: 0 0 28px 28px;
}

.cover > svg,
.cover > img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.change-cover {
  position: absolute;
  top: 12px;
  right: 12px;
  padding: 4px 12px;
  border-radius: 999px;
  background: var(--bg);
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

.photo {
  position: absolute;
  inset: 14px;
  display: block;
  overflow: hidden;
  border-radius: 50%;
  cursor: pointer;
}

.photo img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.hint {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgb(0 0 0 / 65%);
  color: #fff;
  font-weight: 600;
  opacity: 0;
}

.photo:hover .hint,
.photo:focus-within .hint {
  opacity: 1;
}

.message {
  padding: 8px 24px 0;
}

.profile {
  display: flex;
  align-items: flex-end;
  gap: 16px;
  margin-top: -52px;
  padding: 0 24px;
  position: relative;
}

.avatar {
  position: relative;
  width: 124px;
  height: 124px;
  flex: none;
}

.ring {
  width: 100%;
  height: 100%;
  transform: rotate(-90deg);
}

.back {
  fill: var(--bg);
  stroke: var(--track);
  stroke-width: 8;
}

.fill {
  fill: none;
  stroke: var(--success);
  stroke-width: 8;
  stroke-linecap: round;
  transition: stroke-dasharray 0.7s cubic-bezier(0.3, 1.4, 0.5, 1);
}

.initials {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--accent);
  color: #fff;
  font-size: 38px;
}

.level {
  position: absolute;
  bottom: -4px;
  left: 50%;
  transform: translateX(-50%);
  padding: 0 12px;
  border-radius: 999px;
  background: var(--success);
  color: var(--bg);
  white-space: nowrap;
}

.info {
  flex: 1;
  min-width: 0;
  display: grid;
  gap: 4px;
}

.name {
  font-size: 28px;
}

.bar {
  height: 16px;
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

.progress {
  min-height: 18px;
  font-size: 12px;
  color: var(--muted);
}

/* Fixed, so the reward shows even when the page is scrolled down. */
.reward-area {
  position: fixed;
  top: 24px;
  left: 0;
  right: 0;
  z-index: 1;
  display: flex;
  justify-content: center;
  pointer-events: none;
}

.reward {
  margin: 0 16px;
  padding: 8px 24px;
  border-radius: 999px;
  background: var(--success);
  color: var(--bg);
  font-size: 22px;
  text-align: center;
  animation: pop 0.5s ease-out;
}

.reward.big {
  font-size: 38px;
}

@keyframes pop {
  from {
    opacity: 0;
    transform: scale(0.4);
  }
  60% {
    opacity: 1;
    transform: scale(1.2);
  }
}
</style>
