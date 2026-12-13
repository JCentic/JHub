// The one list of tools on the screen side. Each adds its pages and menu entry here.
import TasksPage from './tasks/TasksPage.vue'

export const routes = [
  { path: '/', name: 'tasks', component: TasksPage },
  { path: '/today', name: 'today', component: TasksPage, props: { todayOnly: true } },
]
export const menu = [
  { to: '/', label: 'Tasks' },
  { to: '/today', label: 'Today' },
]
