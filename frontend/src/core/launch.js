// Opening an app grows it out of its icon, and closing shrinks it back.
import { reactive } from 'vue'

export const launch = reactive({ name: 'page', origin: '50% 50%' })

// Remembers where the icon is. A keyboard "click" opens without motion.
export function from(event) {
  const box = event.currentTarget.getBoundingClientRect()
  launch.origin = `${box.left + box.width / 2}px ${box.top + box.height / 2}px`
  launch.instant = event.detail === 0
}

export function followRoutes(router) {
  router.beforeEach((to, previous) => {
    if (previous.name === 'home') launch.name = launch.instant ? 'none' : 'open'
    else if (to.name === 'home') launch.name = 'close'
    else launch.name = 'page'
    launch.instant = false
  })
}
