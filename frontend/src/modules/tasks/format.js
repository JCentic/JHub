export function reasonColor(task) {
  return task.group === 'overdue' ? 'var(--danger)' : 'var(--muted)'
}

// The reason shown under a title.
export function reason(task) {
  return task.why
}
