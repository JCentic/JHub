import * as api from './api'

// Saves the form. `created` is told as soon as the task exists, so that trying
// again after a failed upload never makes a second one.
export async function saveTask(task, data, newFiles, created) {
  const saved = task ? await api.updateTask(task.id, data) : await api.createTask(data)
  created(saved)
  while (newFiles.length) {
    await api.addFile(saved.id, newFiles[0])
    newFiles.shift()
  }
}
