<script setup>
import { RouterLink, RouterView, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

async function logout() {
  try {
    await auth.logout()
    router.push('/')
  } catch (error) {
    console.error('Logout failed', error)
    alert('Logout failed. Please try again.')
  }
}
</script>

<template>
  <div class="min-h-screen bg-slate-950 text-slate-100">
    <header class="border-b border-slate-800">
      <nav class="mx-auto flex max-w-4xl items-center justify-between gap-4 px-4 py-3">
        <RouterLink to="/" class="text-lg font-bold tracking-tight">Survive or Die</RouterLink>

        <!-- Rendered once /api/me has answered, so it never flickers between the two states -->
        <div v-if="auth.loaded" class="text-sm text-slate-300">
          <template v-if="auth.isLoggedIn">
            <span class="text-slate-100">{{ auth.user.displayName }}</span>
            ·
            <RouterLink to="/me/results" class="hover:text-white hover:underline">My results</RouterLink>
            ·
            <button type="button" class="cursor-pointer hover:text-white hover:underline" @click="logout">
              Log out
            </button>
          </template>
          <button
            v-else
            type="button"
            class="cursor-pointer rounded-md bg-white px-3 py-1.5 font-medium text-slate-900 hover:bg-slate-200"
            @click="auth.login()"
          >
            Log in with Google
          </button>
        </div>
      </nav>
    </header>

    <main class="mx-auto max-w-4xl px-4 py-8">
      <RouterView />
    </main>
  </div>
</template>
