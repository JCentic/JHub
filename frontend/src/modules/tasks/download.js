import * as api from './api'

export async function downloadFile(taskId, file) {
  const url = URL.createObjectURL(await api.getFile(taskId, file.id))
  const link = document.createElement('a')
  link.href = url
  link.download = file.name
  link.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
