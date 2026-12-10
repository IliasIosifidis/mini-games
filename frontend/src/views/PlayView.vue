<script setup>
// Plays one game. Everything on this page comes from the game's schema (GET /api/games/{id}):
// no game is known in advance.
import { nextTick, ref, useTemplateRef, watch } from 'vue'
import { RouterLink } from 'vue-router'
import * as api from '@/api'
import { useAuthStore } from '@/stores/auth'
import { percent } from '@/format'
import {
  backgroundUrl,
  fieldImageUrl,
  fontClass,
  headerImageUrl,
  paletteClass,
  imageStyle,
  resultImageUrl,
} from '@/gameThemes'
import GameField from '@/components/GameField.vue'

const props = defineProps({
  id: { type: String, required: true }, // the :id of /games/:id
})

const auth = useAuthStore()

// Dark fade over a card's picture, strongest on the left where the text is.
const IMAGE_FADE = 'bg-linear-to-r from-black/90 via-black/70 to-black/10'

const game = ref(null) // GameSchema, null while loading
const loadError = ref(null)
const values = ref({}) // field name -> current input value
const fieldErrors = ref({}) // field name -> error message from a 422 answer
const formError = ref(null) // an error that belongs to no single field
const submitting = ref(false)
const result = ref(null) // PlayResponse of the last submission
const resultCard = useTemplateRef('resultCard')

// Load the schema when the page opens, and again if the URL changes to another game.
watch(() => props.id, loadGame, { immediate: true })

async function loadGame() {
  game.value = null
  loadError.value = null
  result.value = null
  fieldErrors.value = {}
  formError.value = null
  try {
    const schema = await api.fetchGame(props.id)
    values.value = initialValues(schema.fields)
    game.value = schema
  } catch (error) {
    loadError.value =
      error.response?.status === 404
        ? 'There is no such game.'
        : 'Could not load the game. Is the backend running?'
  }
}

function initialValues(fields) {
  const initial = {}
  for (const field of fields) {
    if (field.kind === 'number') {
      initial[field.name] = field.min ?? 0
    } else if (field.kind === 'category') {
      initial[field.name] = field.options[0]?.value ?? ''
    } else if (field.kind === 'boolean') {
      initial[field.name] = false
    }
  }
  return initial
}

async function play() {
  submitting.value = true
  fieldErrors.value = {}
  formError.value = null
  result.value = null
  try {
    result.value = await api.playGame(props.id, buildFeatures())
    // The card appears under the button; on a long form that can be below the fold.
    await nextTick()
    resultCard.value?.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
  } catch (error) {
    if (error.response?.status === 422) {
      showValidationErrors(error.response.data)
    } else {
      console.error('Play failed', error)
      formError.value = 'Something went wrong. Please try again.'
    }
  } finally {
    submitting.value = false
  }
}

// The request's "features": one entry per schema field, numbers as JSON numbers.
// An emptied number input holds '' and is sent as null; the backend answers "required".
function buildFeatures() {
  const features = {}
  for (const field of game.value.fields) {
    const value = values.value[field.name]
    features[field.name] = value === '' ? null : value
  }
  return features
}

// 422 body: { detail: [{ field, error }, ...] }. Each error goes next to its input;
// errors about anything else (e.g. an unknown field) go above the submit button.
function showValidationErrors(body) {
  const problems = Array.isArray(body?.detail) ? body.detail : []
  const fieldNames = game.value.fields.map((field) => field.name)
  const errors = {}
  const otherErrors = []
  for (const problem of problems) {
    if (fieldNames.includes(problem.field)) {
      errors[problem.field] = problem.error
    } else {
      otherErrors.push(`${problem.field}: ${problem.error}`)
    }
  }
  fieldErrors.value = errors
  if (otherErrors.length > 0) {
    formError.value = otherErrors.join(', ')
  } else if (problems.length === 0) {
    formError.value = 'Some answers are not valid.'
  }
}
</script>

<template>
  <p v-if="loadError" class="text-red-400">
    {{ loadError }}
    <RouterLink to="/" class="text-slate-300 underline hover:text-white">Back to the games</RouterLink>
  </p>
  <p v-else-if="!game" class="text-slate-400">Loading…</p>

  <article v-else class="space-y-5" :class="[fontClass(game.id), paletteClass(game.id)]">
    <!-- The game's picture fills the whole window behind the page, darkened for readability.
         -z-10 puts it under the content; the page colour itself is on <body> (main.css). -->
    <div
      v-if="backgroundUrl(game.id)"
      class="fixed inset-0 -z-10 bg-cover"
      :style="{ ...imageStyle(backgroundUrl(game.id)), backgroundPosition: 'center 35%' }"
      aria-hidden="true"
    >
      <div class="size-full bg-slate-950/70"></div>
    </div>

    <RouterLink to="/" class="inline-block text-sm text-slate-300 hover:text-white">← All games</RouterLink>

    <header
      class="overflow-hidden border border-slate-800 bg-black/50 bg-cover bg-center"
      :style="imageStyle(headerImageUrl(game.id))"
    >
      <div class="px-6 py-8" :class="headerImageUrl(game.id) && IMAGE_FADE">
        <h1 class="text-3xl font-bold">{{ game.title }}</h1>
        <p class="mt-2 max-w-xl text-slate-300">{{ game.description }}</p>
      </div>
    </header>

    <!-- novalidate: the browser still marks bad values red but does not block the submit.
         The backend is the source of truth; its 422 errors appear next to the fields. -->
    <form novalidate class="space-y-5 pt-3" @submit.prevent="play">
      <GameField
        v-for="field in game.fields"
        :key="field.name"
        v-model="values[field.name]"
        :field="field"
        :error="fieldErrors[field.name]"
        :image="fieldImageUrl(game.id, field.name)"
      />

      <p v-if="formError" class="text-sm text-red-400">{{ formError }}</p>

      <button
        type="submit"
        :disabled="submitting"
        class="w-full cursor-pointer border border-white/30 bg-black/50 px-4 py-4 text-2xl font-semibold text-white hover:border-white/60 hover:bg-black/70 disabled:cursor-wait disabled:opacity-50"
      >
        {{ submitting ? 'Asking the model…' : 'Reveal my fate' }}
      </button>
    </form>

    <section
      v-if="result"
      ref="resultCard"
      class="scroll-mb-8 overflow-hidden border border-slate-800 bg-black/50 bg-cover bg-center"
      :style="imageStyle(resultImageUrl(game.id))"
      aria-live="polite"
    >
      <div class="p-6" :class="resultImageUrl(game.id) && IMAGE_FADE">
        <p class="text-xs uppercase tracking-wide text-slate-400">The model says</p>
        <h2 class="mt-1 text-3xl font-bold">{{ result.prediction.label }}</h2>
        <p class="mt-2 text-slate-300">{{ result.prediction.message }}</p>
        <p class="mt-4 text-sm text-slate-400">Confidence {{ percent(result.prediction.confidence) }}</p>

        <ul class="mt-4 space-y-3">
          <li v-for="option in result.prediction.probabilities" :key="option.value">
            <div class="flex justify-between text-sm">
              <span>{{ option.label }}</span>
              <span class="text-slate-400">{{ percent(option.probability) }}</span>
            </div>
            <div class="mt-1 h-2 bg-slate-800">
              <div
                class="h-2"
                :class="option.value === result.prediction.outcome ? 'bg-white' : 'bg-slate-500'"
                :style="{ width: percent(option.probability) }"
              ></div>
            </div>
          </li>
        </ul>

        <p v-if="result.resultId" class="mt-6 text-sm text-emerald-400">
          Saved to your <RouterLink to="/me/results" class="underline">results</RouterLink>.
        </p>
      </div>
    </section>

    <p v-if="auth.loaded && !auth.isLoggedIn" class="text-sm text-slate-300">
      Playing as a guest — results are not saved.
      <button type="button" class="cursor-pointer underline hover:text-white" @click="auth.login()">Log in</button>
      to keep them.
    </p>
  </article>
</template>
