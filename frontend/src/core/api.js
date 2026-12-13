// Every call to the server goes through here.
import { token, setToken } from './session'

const UNREACHABLE = "Can't reach JHub. Check that the server is running."

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status
  }
}

async function send(method, url, body) {
  const headers = {}
  // A file upload sets its own content type.
  const isForm = body instanceof FormData
  if (body !== undefined && !isForm) headers['Content-Type'] = 'application/json'
  const sentToken = token.value
  if (sentToken) headers.Authorization = `Bearer ${sentToken}`

  let response
  try {
    response = await fetch(url, {
      method,
      headers,
      body: isForm || body === undefined ? body : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(UNREACHABLE, 0)
  }

  if (response.ok) return response
  const data = await response.json().catch(() => null)

  // The saved token no longer works, so go back to the sign-in screen.
  if (response.status === 401 && sentToken) setToken(null)
  const detail = Array.isArray(data?.detail) ? data.detail[0]?.msg : data?.detail
  throw new ApiError(detail || UNREACHABLE, response.status)
}

export async function request(method, url, body) {
  const response = await send(method, url, body)
  if (response.status === 204) return null
  return response.json()
}

// For pictures, which cannot be loaded by an address alone: it has no token.
export async function requestFile(url) {
  const response = await send('GET', url)
  return response.blob()
}
