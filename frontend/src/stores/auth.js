// Who is using the app: a logged-in user or a guest. Shared by the header and the pages.
import { defineStore } from 'pinia'
import * as api from '@/api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null, // { id, displayName } when logged in, null for guests
    loaded: false, // true once the backend has told us who we are
  }),

  getters: {
    isLoggedIn: (state) => state.user !== null,
  },

  actions: {
    async loadUser() {
      try {
        this.user = await api.fetchMe()
      } catch (error) {
        console.error('Could not load the current user', error)
        this.user = null // backend unreachable: behave as a guest
      } finally {
        this.loaded = true
      }
    },

    login() {
      // A full page navigation, not an API call: the backend sends the browser to Google,
      // and Google sends it back to the backend, which then redirects to "/".
      window.location.href = '/oauth2/authorization/google'
    },

    async logout() {
      await api.logout()
      this.user = null
    },

    async deleteAccount() {
      await api.deleteMe()
      this.user = null
    },
  },
})
