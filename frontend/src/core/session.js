import { ref } from 'vue'

const KEY = 'jhub-token'

// Kept only while this tab is open, so opening JHub again asks for the PIN.
export const token = ref(sessionStorage.getItem(KEY))
// Removes the long-lived copy an earlier version saved.
localStorage.removeItem(KEY)

export function setToken(value) {
  token.value = value
  if (value) sessionStorage.setItem(KEY, value)
  else sessionStorage.removeItem(KEY)
}
