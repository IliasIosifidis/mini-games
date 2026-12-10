import { fileURLToPath, URL } from 'node:url'

import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  // Where the Spring backend listens during development. Defaults to the local backend;
  // set BACKEND_URL (e.g. in the git-ignored .env.development.local) to use a deployed one instead.
  const env = loadEnv(mode, process.cwd(), '')
  const target = env.BACKEND_URL || 'http://localhost:8080'

  // Written as an object on purpose: Vite expands the short string form
  // ('/api': 'http://localhost:8080') to changeOrigin: true, which would break the local login (see below).
  //
  // Local backend: changeOrigin: false keeps the browser's Host header, so the backend receives
  // "Host: localhost:5173", builds Google's redirect_uri for the dev server, and the whole login
  // flow stays on :5173.
  // Remote backend: its ingress routes by Host, so the Host header must be the remote's own name
  // (changeOrigin: true). Browsing works; Google login would end up on the remote site.
  const isLocal = /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?\/?$/.test(target)
  const backend = { target, changeOrigin: !isLocal }

  return {
    plugins: [vue(), tailwindcss()],
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url)),
      },
    },
    server: {
      // Paths that belong to the backend are forwarded to it, so the browser only ever talks to
      // localhost:5173 (same origin: no CORS, cookies just work).
      proxy: {
        '/api': backend,
        '/oauth2': backend,
        '/login': backend,
        '/logout': backend,
      },
    },
  }
})
