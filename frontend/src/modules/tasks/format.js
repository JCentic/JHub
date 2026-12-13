// Whole days from today to a "YYYY-MM-DD" date, on this computer's calendar.
function daysUntil(isoDate) {
  const [year, month, day] = isoDate.split('-').map(Number)
  const today = new Date()
  const from = Date.UTC(today.getFullYear(), today.getMonth(), today.getDate())
  return (Date.UTC(year, month - 1, day) - from) / 86_400_000
}

// The big number in the circle beside the top task.
export function keyFigure(task) {
  if (task.score !== null) {
    return { big: `${Math.round(task.score * 100)}%`, small: 'of free time' }
  }
  if (task.warning) return { big: '!', small: 'no free time' }
  if (!task.due_date) return { big: 'Any', small: 'time' }

  const days = daysUntil(task.due_date)
  if (days < 0) return { big: `${-days}d`, small: 'late' }
  if (days === 0) {
    const small = task.group === 'overdue' ? 'late today' : 'due today'
    return { big: task.due_time ? task.due_time.slice(0, 5) : 'Now', small }
  }
  return { big: `${days}d`, small: 'left' }
}

export function reasonColor(task) {
  if (task.group === 'overdue') return 'var(--danger)'
  if (task.warning) return 'var(--warning)'
  return 'var(--muted)'
}

// The reason shown under a title, with the warning said in words too.
export function reason(task) {
  return task.warning ? `${task.why}. You may not finish in time.` : task.why
}
