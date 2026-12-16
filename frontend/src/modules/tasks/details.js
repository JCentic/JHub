// A task's due date, written out for the task page.

export function when(task) {
  if (!task.due_date) return 'No due date'
  const [year, month, day] = task.due_date.split('-').map(Number)
  const [hour, minute] = (task.due_time ?? '00:00').split(':').map(Number)
  const due = new Date(year, month - 1, day, hour, minute)
  const date = due.toLocaleDateString(undefined, {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
  })
  if (!task.due_time) return date
  return `${date}, ${due.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })}`
}
