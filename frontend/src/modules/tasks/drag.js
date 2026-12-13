// Dragging one task onto another. Our own type, so dropped text or files are ignored.
const TYPE = 'application/x-jhub-task'

export function startDrag(event, task) {
  event.dataTransfer.setData(TYPE, String(task.id))
  event.dataTransfer.effectAllowed = 'move'
}

export function allowDrop(event) {
  if (event.dataTransfer.types.includes(TYPE)) event.preventDefault()
}

// The id of the dragged task, or null when something else was dropped.
export function draggedId(event) {
  const id = event.dataTransfer.getData(TYPE)
  if (!id) return null
  event.preventDefault()
  return Number(id)
}
