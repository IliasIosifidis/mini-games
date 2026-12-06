// Client-side pages. Never add routes under /api, /login, /logout or /oauth2:
// those paths are forwarded to the backend (by Vite in dev, by nginx in the container).
import { createRouter, createWebHistory } from 'vue-router'
import GameListView from '../views/GameListView.vue'
import PlayView from '../views/PlayView.vue'
import ResultsView from '../views/ResultsView.vue'
import NotFoundView from '../views/NotFoundView.vue'

const router = createRouter({
  // "History mode": real URLs like /games/titanic (no #). The web server must answer
  // index.html for these paths; nginx does it with try_files.
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'games', component: GameListView },
    // props: true passes the :id path parameter to the view as a prop
    { path: '/games/:id', name: 'play', component: PlayView, props: true },
    { path: '/me/results', name: 'results', component: ResultsView },
    { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFoundView },
  ],
})

export default router
