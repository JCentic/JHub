// The one list of tools on the screen side. Each adds its pages and menu entry here.
import TasksPage from './tasks/TasksPage.vue'

export const routes = [{ path: '/', name: 'tasks', component: TasksPage }]
export const menu = [{ to: '/', label: 'Tasks' }]
