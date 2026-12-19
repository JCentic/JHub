// Apps with their own folder. external-apps.json is the list, and the server
// reads the same file.
import apps from './external-apps.json'
import ExternalPage from './ExternalPage.vue'

export const externalApps = apps.map((app) => ({
  short: app.name,
  to: `/${app.id}`,
  icon: app.icon,
  color: app.color,
}))

export const externalRoutes = apps.map((app) => ({
  path: `/${app.id}`,
  name: app.id,
  component: ExternalPage,
  props: { id: app.id, name: app.name },
  // These bring their own layout, so they get the whole window.
  meta: { wide: true },
}))
