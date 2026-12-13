import { ref } from 'vue'
import { request } from './api'

// null until the server has answered.
export const xp = ref(null)

export async function loadXp() {
  try {
    xp.value = await request('GET', '/api/v1/xp')
  } catch {
    // The header keeps the last value. The page shows its own error.
  }
}

// What finishing something adds now, after the daily limit.
export function xpGain(worth) {
  return xp.value ? Math.min(worth, xp.value.left_today) : worth
}
