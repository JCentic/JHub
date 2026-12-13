export function hours(value) {
  if (value > 0 && value < 1) return `${Math.round(value * 60)} min`
  return `${Math.round(value * 10) / 10} h`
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
