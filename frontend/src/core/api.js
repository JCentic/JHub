// Every call to the server goes through here.
import { token, setToken } from './session'

const UNREACHABLE = "Can't reach JHub. Check that the server is running."

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status
  }
}

export async function request(method, url, body) {
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  const sentToken = token.value
  if (sentToken) headers.Authorization = `Bearer ${sentToken}`

  let response
  try {
    response = await fetch(url, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(UNREACHABLE, 0)
  }

  if (response.status === 204) return null
  const data = await response.json().catch(() => null)
  if (response.ok) return data

  // The saved token no longer works, so go back to the sign-in screen.
  if (response.status === 401 && sentToken) setToken(null)
  const detail = Array.isArray(data?.detail) ? data.detail[0]?.msg : data?.detail
  throw new ApiError(detail || UNREACHABLE, response.status)
}
