import { request } from './api'
import { leave } from './preloader'
import { setToken } from './session'

export function lock() {
  return leave(async () => {
    try {
      await request('POST', '/api/v1/auth/logout')
    } catch {
      // Lock the screen even if the server can't be reached.
    }
    setToken(null)
  })
}
