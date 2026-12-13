// How the to-do tool appears on the home screen and in Settings.
import { listTasks } from './api'
import FreeTime from './FreeTime.vue'
import NextWidget from './NextWidget.vue'

export const tool = {
  name: 'To-do list',
  short: 'To-do',
  to: '/tasks',
  icon: 'M11 6h9M11 12h9M11 18h9M3 6l1.5 1.5L7 5M3 12l1.5 1.5L7 11M3 18l1.5 1.5L7 17',
  color: 'var(--accent)',
  widget: NextWidget,
  settings: FreeTime,
  // The red number on the icon.
  badge: async () => (await listTasks()).filter((task) => task.group === 'overdue').length,
}
