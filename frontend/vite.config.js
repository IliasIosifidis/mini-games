import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'

// Where the Spring backend listens during local development.
// Written as an object on purpose: Vite expands the short string form
// ('/api': 'http://localhost:8080') to changeOrigin: true, which would break the login (see below).
const backend = { target: 'http://localhost:8080', changeOrigin: false }

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue(), tailwindcss()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    // Paths that belong to the backend are forwarded to it, so the browser only ever talks to
    // localhost:5173 (same origin: no CORS, cookies just work).
    //
    // changeOrigin: false keeps the browser's Host header: the backend must receive
    // "Host: localhost:5173" so it builds Google's redirect_uri for the dev server and the
    // whole login flow stays on :5173.
    proxy: {
      '/api': backend,
      '/oauth2': backend,
      '/login': backend,
      '/logout': backend,
    },
  },
})
