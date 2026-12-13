import { request } from './api'
import { setToken } from './session'

export async function lock() {
  try {
    await request('POST', '/api/v1/auth/logout')
  } catch {
    // Lock the screen even if the server can't be reached.
  }
  setToken(null)
}
