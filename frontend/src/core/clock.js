import { onUnmounted, ref } from 'vue'

// The time shown in the corner, like a phone's.
export function useClock() {
  const now = ref(new Date())
  const timer = setInterval(() => (now.value = new Date()), 10_000)
  onUnmounted(() => clearInterval(timer))
  return now
}

export const clockText = (date) =>
  date.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })
