// Fonts are bundled from the package, so nothing loads from the internet.
import '@fontsource/nunito/800.css'
import '@fontsource/nunito/900.css'
import './assets/main.css'

import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(router)

app.mount('#app')
