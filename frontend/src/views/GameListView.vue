<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import * as api from '@/api'
import { percent } from '@/format'
import { backgroundStyle, fontClass, imageStyle } from '@/gameThemes'
import AuthMenu from '@/components/AuthMenu.vue'

const games = ref(null) // null while loading
const loadFailed = ref(false)

onMounted(async () => {
  try {
    games.value = await api.fetchGames()
  } catch (error) {
    console.error('Could not load the games', error)
    loadFailed.value = true
  }
})
</script>

<template>
  <!-- The home page's picture fills the whole window behind the page, lightly darkened.
       Same layering as a game's backdrop in PlayView (-z-10, page colour on <body>). -->
  <div
    class="fixed inset-0 -z-10 bg-cover bg-center"
    :style="imageStyle('/random_bg.png')"
    aria-hidden="true"
  >
    <div class="size-full bg-black/30"></div>
  </div>

  <div class="flex flex-wrap items-center justify-between gap-4">
    <h1 class="font-swanky text-2xl font-bold">Pick a Game</h1>
    <AuthMenu />
  </div>

  <p v-if="loadFailed" class="mt-8 text-red-400">Could not load the games. Is the backend running?</p>
  <p v-else-if="!games" class="mt-8 text-slate-400">Loading…</p>

  <ul v-else class="mt-8 space-y-4">
    <li v-for="game in games" :key="game.id">
      <RouterLink
        :to="`/games/${game.id}`"
        class="block overflow-hidden border border-slate-800 bg-black/50 bg-cover bg-center transition hover:border-slate-500"
        :class="fontClass(game.id)"
        :style="backgroundStyle(game.id)"
      >
        <!-- Dark gradient keeps the text readable when the game has a background image -->
        <div class="bg-linear-to-r from-slate-950/90 via-slate-950/70 to-slate-950/10 px-6 py-8">
          <h2 class="text-2xl font-semibold">{{ game.title }}</h2>
          <p class="mt-2 max-w-xl text-slate-300">{{ game.description }}</p>
          <p class="mt-4 text-xs text-slate-400">Model accuracy {{ percent(game.accuracy) }}</p>
        </div>
      </RouterLink>
    </li>
  </ul>
</template>
