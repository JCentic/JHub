import { ref } from 'vue'

// Plays the first time in a tab: not on a refresh or after Lock.
const OPENED = 'jhub-opened'
export const calm = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

export const playing = ref(!sessionStorage.getItem(OPENED) && !calm())
sessionStorage.setItem(OPENED, 'yes')
// True until the loader starts to open, so the page behind waits to animate.
export const covered = ref(playing.value)

export function replay() {
  covered.value = true
  playing.value = true
}

// The desktop app asks for the opening again when it is opened after being closed.
window.addEventListener('jhub-reopen', () => {
  if (!calm()) replay()
})

// The doors between the PIN screen and the tools: null, 'closing' or 'opening'.
export const doors = ref(null)
// True while the tools page should make its entrance.
export const arriving = ref(false)

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

// Closes the doors, swaps the page behind them, then opens them.
export async function enter(swap) {
  if (calm()) return swap()
  doors.value = 'closing'
  await wait(600)
  arriving.value = true
  await swap()
  await wait(350)
  doors.value = 'opening'
  await wait(1000)
  doors.value = null
  arriving.value = false
}
