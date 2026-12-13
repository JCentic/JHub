<!-- Two doors that shut over the PIN screen and open onto the tools. -->
<script setup>
import { doors } from './preloader'
</script>

<template>
  <div v-if="doors" class="doors" :class="doors" aria-hidden="true">
    <div class="door left"></div>
    <div class="door right"></div>
    <div class="words"><span>Welcome</span> <em>back</em></div>
  </div>
</template>

<style scoped>
.doors {
  --cut: cubic-bezier(0.76, 0, 0.24, 1);
  position: fixed;
  inset: 0;
  z-index: 10;
  overflow: hidden;
  color: #f5f5f0;
}

.door {
  position: absolute;
  top: 0;
  bottom: 0;
  width: calc(50% + 1px);
  background: #0e0e0e;
}

.left {
  left: 0;
  border-right: 1px solid rgb(245 245 240 / 35%);
  animation: from-left 0.55s var(--cut) both;
}

.right {
  right: 0;
  animation: from-right 0.55s var(--cut) both;
}

.words {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.28em;
  font:
    600 clamp(40px, 9vw, 112px) 'Segoe UI Variable Display',
    'Segoe UI',
    system-ui,
    sans-serif;
  letter-spacing: -0.045em;
  animation: words-in 0.5s cubic-bezier(0.16, 1, 0.3, 1) 0.3s both;
}

em {
  font-family: Georgia, 'Times New Roman', serif;
  font-weight: 400;
  letter-spacing: normal;
}

.opening {
  pointer-events: none;
}

.opening .left {
  animation: none;
  transition: transform 0.9s var(--cut) 0.1s;
  transform: translateX(-101%);
}

.opening .right {
  animation: none;
  transition: transform 0.9s var(--cut) 0.1s;
  transform: translateX(101%);
}

.opening .words {
  animation: words-out 0.35s ease-out both;
}

/* Vue keeps the same elements, so the doors slide from where they are. */
@keyframes from-left {
  from {
    transform: translateX(-101%);
  }
}

@keyframes from-right {
  from {
    transform: translateX(101%);
  }
}

@keyframes words-in {
  from {
    opacity: 0;
    transform: translateY(32px);
  }
}

@keyframes words-out {
  to {
    opacity: 0;
    transform: scale(1.25);
  }
}
</style>
