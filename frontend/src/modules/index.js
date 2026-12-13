// The one list of tools on the screen side. Each adds its pages and app here.
import TaskPage from './tasks/TaskPage.vue'
import TasksPage from './tasks/TasksPage.vue'
import { tool as tasks } from './tasks/tool'

export const tools = [tasks]
export const routes = [
  { path: '/tasks', name: 'tasks', component: TasksPage },
  { path: '/tasks/today', name: 'today', component: TasksPage, props: { todayOnly: true } },
  // `back` is where the top left button goes. Without it, that is the home screen.
  {
    path: '/tasks/:id(\\d+)',
    name: 'task',
    component: TaskPage,
    props: true,
    meta: { back: { to: '/tasks', label: 'To-do list' } },
  },
]
