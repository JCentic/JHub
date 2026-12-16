// How close a task's deadline is. The times match the reminders.
const MINUTE = 60_000
const HOUR = 60 * MINUTE
const DAY = 24 * HOUR

// A date without a time counts as due at 6 PM, the same as in the reminders.
function dueAt(task) {
  const [year, month, day] = task.due_date.split('-').map(Number)
  const [hour, minute] = (task.due_time ?? '18:00').split(':').map(Number)
  return new Date(year, month - 1, day, hour, minute)
}

function left(time) {
  if (time >= DAY) {
    const days = Math.floor(time / DAY)
    return `${days} day${days === 1 ? '' : 's'} left`
  }
  if (time >= HOUR) return `${Math.floor(time / HOUR)} h left`
  return `${Math.max(Math.ceil(time / MINUTE), 1)} min left`
}

export function countdown(task, now) {
  if (task.group === 'overdue') return { share: 1, color: 'var(--danger)', text: 'Overdue' }
  if (!task.due_date) return { share: null, text: 'No deadline' }

  const time = dueAt(task) - now
  // Only for a task with no time, between 6 PM and midnight.
  if (time <= 0) return { share: 1, color: 'var(--warning)', text: 'Due tonight' }

  let color = 'var(--accent)'
  if (time <= 30 * MINUTE) color = 'var(--danger)'
  else if (time <= 3 * HOUR) color = 'var(--warning)'
  return { share: Math.max(1 - time / DAY, 0), color, text: left(time) }
}
