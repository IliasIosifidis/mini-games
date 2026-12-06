<script setup>
// The logged-in user's latest results. Guests get a login prompt (the backend answers 401).
import { onMounted, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import * as api from '@/api'
import { useAuthStore } from '@/stores/auth'
import { dateTime, percent } from '@/format'

const auth = useAuthStore()
const router = useRouter()

const status = ref('loading') // 'loading' | 'guest' | 'error' | 'ready'
const results = ref([]) // ResultView[]
const gameTitles = ref({}) // gameId -> title
const outcomeLabels = ref({}) // gameId -> { outcome value -> label }, e.g. { titanic: { '1': 'Survived' } }

onMounted(loadResults)

async function loadResults() {
  try {
    const [myResults, games] = await Promise.all([api.fetchMyResults(), api.fetchGames()])
    results.value = myResults
    gameTitles.value = Object.fromEntries(games.map((game) => [game.id, game.title]))
    outcomeLabels.value = await loadOutcomeLabels(myResults)
    status.value = 'ready'
  } catch (error) {
    if (error.response?.status === 401) {
      status.value = 'guest'
    } else {
      console.error('Could not load results', error)
      status.value = 'error'
    }
  }
}

// Results store raw outcome values ('0', '1', ...); the labels are in each game's schema.
// Fetch the schema of every game that appears (at most a handful). If one fails, its raw values are shown.
async function loadOutcomeLabels(myResults) {
  const gameIds = [...new Set(myResults.map((result) => result.gameId))]
  const schemas = await Promise.all(gameIds.map((gameId) => api.fetchGame(gameId).catch(() => null)))
  const labels = {}
  for (const schema of schemas) {
    if (schema) {
      labels[schema.id] = Object.fromEntries(schema.classes.map((c) => [c.value, c.label]))
    }
  }
  return labels
}

function gameTitle(result) {
  return gameTitles.value[result.gameId] ?? result.gameId
}

function outcomeLabel(result) {
  return outcomeLabels.value[result.gameId]?.[result.outcome] ?? result.outcome
}

async function deleteAccount() {
  if (!confirm('Delete your account and all your results? This cannot be undone.')) {
    return
  }
  try {
    await auth.deleteAccount()
    router.push('/')
  } catch (error) {
    console.error('Account deletion failed', error)
    alert('Could not delete the account. Please try again.')
  }
}
</script>

<template>
  <h1 class="text-3xl font-bold">My results</h1>

  <p v-if="status === 'loading'" class="mt-8 text-slate-400">Loading…</p>

  <div v-else-if="status === 'guest'" class="mt-8 space-y-4">
    <p class="text-slate-300">Log in to keep and see your results.</p>
    <button
      type="button"
      class="cursor-pointer rounded-md bg-white px-4 py-2 font-medium text-slate-900 hover:bg-slate-200"
      @click="auth.login()"
    >
      Log in with Google
    </button>
  </div>

  <p v-else-if="status === 'error'" class="mt-8 text-red-400">Could not load your results. Please try again later.</p>

  <template v-else>
    <p v-if="results.length === 0" class="mt-8 text-slate-400">
      No results yet. <RouterLink to="/" class="underline hover:text-white">Play a game</RouterLink> to get one.
    </p>

    <div v-else class="mt-8 overflow-x-auto rounded-xl border border-slate-800">
      <table class="w-full text-left text-sm">
        <thead class="bg-slate-900 text-slate-400">
          <tr>
            <th class="px-4 py-3 font-medium">Game</th>
            <th class="px-4 py-3 font-medium">Outcome</th>
            <th class="px-4 py-3 text-right font-medium">Confidence</th>
            <th class="px-4 py-3 font-medium">Played</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-800">
          <tr v-for="result in results" :key="result.id">
            <td class="px-4 py-3">
              <RouterLink :to="`/games/${result.gameId}`" class="hover:underline">{{ gameTitle(result) }}</RouterLink>
            </td>
            <td class="px-4 py-3">{{ outcomeLabel(result) }}</td>
            <td class="px-4 py-3 text-right tabular-nums">{{ percent(result.confidence) }}</td>
            <td class="px-4 py-3 text-slate-400">{{ dateTime(result.playedAt) }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <section class="mt-16 border-t border-slate-800 pt-6">
      <h2 class="text-sm font-semibold text-slate-300">Delete account</h2>
      <p class="mt-1 text-sm text-slate-500">Removes your account, all your results and logs you out everywhere.</p>
      <button
        type="button"
        class="mt-3 cursor-pointer rounded-md border border-red-800 px-3 py-1.5 text-sm text-red-400 hover:bg-red-950"
        @click="deleteAccount"
      >
        Delete my account
      </button>
    </section>
  </template>
</template>
