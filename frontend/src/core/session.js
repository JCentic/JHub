import { ref } from 'vue'

const KEY = 'jhub-token'

export const token = ref(localStorage.getItem(KEY))

export function setToken(value) {
  token.value = value
  if (value) localStorage.setItem(KEY, value)
  else localStorage.removeItem(KEY)
}
