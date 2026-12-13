// The one list of tools on the screen side. Each adds its pages, menu and home tile here.
import TaskPage from './tasks/TaskPage.vue'
import TasksPage from './tasks/TasksPage.vue'
import { tool as tasks } from './tasks/tool'

export const tools = [tasks]
export const routes = [
  { path: '/tasks', name: 'tasks', component: TasksPage },
  { path: '/tasks/today', name: 'today', component: TasksPage, props: { todayOnly: true } },
  // `bare` pages have no profile header or menu.
  {
    path: '/tasks/:id(\\d+)',
    name: 'task',
    component: TaskPage,
    props: true,
    meta: { bare: true },
  },
]
export const menu = [
  { to: '/tasks', label: 'Tasks' },
  { to: '/tasks/today', label: 'Today' },
]
