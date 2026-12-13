// How the to-do tool appears on the home page.
import { listTasks } from './api'

async function summary() {
  const tasks = await listTasks()
  if (!tasks.length) return 'All clear. Go play.'
  const late = tasks.filter((task) => task.group === 'overdue').length
  const overdue = late ? `, ${late} overdue` : ''
  return `${tasks.length} open${overdue}. Next up: ${tasks[0].title}.`
}

export const tool = {
  name: 'To-do list',
  to: '/tasks',
  icon: 'M11 6h9M11 12h9M11 18h9M3 6l1.5 1.5L7 5M3 12l1.5 1.5L7 11M3 18l1.5 1.5L7 17',
  summary,
}
