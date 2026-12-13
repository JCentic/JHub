<!-- "JCentic Hub", with each letter rising from behind its own edge. -->
<script setup>
defineProps({
  // Seconds before the first letter moves.
  delay: { type: Number, default: 0 },
  // The letters sink back, last one first.
  backwards: { type: Boolean, default: false },
})
const WORDS = [
  { text: 'JCentic', from: 0 },
  { text: 'Hub', from: 7 },
]
// The place of the last letter, counting from zero.
const LAST = 9
const STEP = 0.045
</script>

<template>
  <span class="wordmark" :class="{ backwards }" role="img" aria-label="JCentic Hub">
    <span v-for="word in WORDS" :key="word.text" class="word" :class="word.text" aria-hidden="true">
      <span v-for="(letter, index) in word.text" :key="index" class="mask">
        <span
          class="letter"
          :style="{
            animationDelay: `${delay + (backwards ? LAST - word.from - index : word.from + index) * STEP}s`,
          }"
        >
          {{ letter }}
        </span>
      </span>
    </span>
  </span>
</template>

<style scoped>
.wordmark {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: center;
  column-gap: 0.28em;
  line-height: 1.1;
  font-family: 'Segoe UI Variable Display', 'Segoe UI', system-ui, sans-serif;
}

.word {
  display: flex;
}

.JCentic {
  font-weight: 600;
  letter-spacing: -0.045em;
}

.Hub {
  font-family: Georgia, 'Times New Roman', serif;
  font-style: italic;
  font-weight: 400;
}

.mask {
  display: inline-block;
  overflow: hidden;
  padding: 0 0.04em 0.12em;
  margin: 0 -0.04em;
}

.letter {
  display: inline-block;
  animation: rise 0.8s cubic-bezier(0.16, 1, 0.3, 1) both;
}

/* The rise, played from its end: up until its turn, then down and gone. */
.backwards .letter {
  animation-direction: reverse;
  animation-duration: 0.55s;
}

@keyframes rise {
  from {
    transform: translateY(115%);
  }
}
</style>
