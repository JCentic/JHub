import { request, requestFile } from '../../core/api'

// The only place the tasks version is written.
const TASKS = '/api/v1/tasks'

export const listTasks = () => request('GET', TASKS)
export const getSettings = () => request('GET', `${TASKS}/settings`)
export const changeSettings = (data) => request('PATCH', `${TASKS}/settings`, data)
export const createTask = (data) => request('POST', TASKS, data)
export const updateTask = (id, data) => request('PATCH', `${TASKS}/${id}`, data)
export const finishTask = (id) => request('POST', `${TASKS}/${id}/finish`)
export const reopenTask = (id) => request('POST', `${TASKS}/${id}/reopen`)
export const deleteTask = (id) => request('DELETE', `${TASKS}/${id}`)
export const restoreTask = (id) => request('POST', `${TASKS}/${id}/restore`)

export const listFiles = (id) => request('GET', `${TASKS}/${id}/files`)
export const getFile = (id, fileId) => requestFile(`${TASKS}/${id}/files/${fileId}`)
export const removeFile = (id, fileId) => request('DELETE', `${TASKS}/${id}/files/${fileId}`)
export const restoreFile = (id, fileId) => request('POST', `${TASKS}/${id}/files/${fileId}/restore`)

export function addFile(id, file) {
  const form = new FormData()
  form.append('file', file)
  return request('POST', `${TASKS}/${id}/files`, form)
}

// No position means the end of the pinned tasks.
export const pinTask = (id, position = null) => request('PUT', `${TASKS}/${id}/pin`, { position })
export const unpinTask = (id) => request('DELETE', `${TASKS}/${id}/pin`)
