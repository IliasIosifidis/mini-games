import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
import { useAuthStore } from './stores/auth'

const app = createApp(App)

app.use(createPinia())
app.use(router)

// Ask the backend whether we are logged in. Not awaited on purpose: the page renders
// right away and the header fills in as soon as the answer arrives.
useAuthStore().loadUser()

app.mount('#app')
