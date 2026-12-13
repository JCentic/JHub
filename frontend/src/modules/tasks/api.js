import { request } from '../../core/api'

// The only place the tasks version is written.
const TASKS = '/api/v1/tasks'

export const listTasks = () => request('GET', TASKS)
export const createTask = (data) => request('POST', TASKS, data)
export const updateTask = (id, data) => request('PATCH', `${TASKS}/${id}`, data)
export const finishTask = (id) => request('POST', `${TASKS}/${id}/finish`)
export const reopenTask = (id) => request('POST', `${TASKS}/${id}/reopen`)
export const deleteTask = (id) => request('DELETE', `${TASKS}/${id}`)
export const restoreTask = (id) => request('POST', `${TASKS}/${id}/restore`)
