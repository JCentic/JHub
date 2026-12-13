import { ref } from 'vue'

// Plays the first time in a tab: not on a refresh or after Lock.
const OPENED = 'jhub-opened'
export const calm = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

export const playing = ref(!sessionStorage.getItem(OPENED) && !calm())
sessionStorage.setItem(OPENED, 'yes')
// True until the loader starts to open, so the page behind waits to animate.
export const covered = ref(playing.value)
// True while the loader plays backwards, before the desktop window closes.
export const closing = ref(false)
// Goes up each time, so the loader starts over.
export const run = ref(0)

export function replay() {
  run.value += 1
  covered.value = true
  playing.value = true
}

// The desktop app closes the window with the opening played backwards. It stays
// at zero, so the page is not seen for a moment when the window appears again.
window.addEventListener('jhub-close', () => {
  if (calm()) return
  closing.value = true
  replay()
})
window.addEventListener('jhub-reopen', () => {
  closing.value = false
  if (!calm()) replay()
})

// The doors between the PIN screen and the tools: null, 'shut', 'opening' or
// 'closing'.
export const doors = ref(null)
// True while the tools page should make its entrance.
export const arriving = ref(false)

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

// The doors start shut over the PIN screen, then open onto the tools.
export async function enter(swap) {
  if (calm()) return swap()
  doors.value = 'shut'
  await wait(400)
  arriving.value = true
  await swap()
  await wait(350)
  doors.value = 'opening'
  await wait(1000)
  doors.value = null
  arriving.value = false
}

// The same backwards: the doors close over the tools and show the PIN screen.
export async function leave(swap) {
  if (calm()) return swap()
  // Already moving.
  if (doors.value) return
  doors.value = 'closing'
  await wait(1400)
  await swap()
  doors.value = null
}
