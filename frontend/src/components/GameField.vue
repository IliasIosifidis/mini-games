<script setup>
// One question of the play form, as a card, chosen by the field's kind in the game schema:
//   number   -> <input type="number"> with min / max / step
//   category -> <select> that shows the labels and holds the values
//   boolean  -> checkbox
// With an image, the picture fills the card and a dark fade on the left keeps the text readable.
import { computed } from 'vue'
import { imageStyle } from '@/gameThemes'

const props = defineProps({
  field: { type: Object, required: true },
  error: { type: String, default: null }, // message from the backend's 422 answer
  image: { type: String, default: null }, // URL of the card's background picture
})

// The field's current value; the parent binds it with v-model.
// Vue converts the number input's text to a JS number by itself ('' when emptied).
const value = defineModel()

const inputId = computed(() => `field-${props.field.name}`)

// "1 – 10", "≥ 0", "≤ 600" or nothing, shown next to number labels
const range = computed(() => {
  const { kind, min, max } = props.field
  if (kind !== 'number') return null
  if (min != null && max != null) return `${min} – ${max}`
  if (min != null) return `≥ ${min}`
  if (max != null) return `≤ ${max}`
  return null
})

// bg-black/50: the card's picture shows through the input.
const inputClasses =
  'mt-3 block w-full border bg-black/50 px-4 py-3 text-lg text-slate-100 focus:outline-none focus:ring-2 focus:ring-slate-400'
</script>

<template>
  <div
    class="overflow-hidden border bg-black/50 bg-cover bg-center"
    :class="error ? 'border-red-500' : 'border-slate-800'"
    :style="imageStyle(image)"
  >
    <div
      class="flex min-h-36 flex-col justify-center px-6 py-6"
      :class="{ 'bg-linear-to-r from-black/90 via-black/70 to-black/10': image }"
    >
      <div class="max-w-md">
        <label v-if="field.kind === 'boolean'" class="flex items-center gap-3 text-lg font-semibold">
          <input v-model="value" type="checkbox" class="size-6 accent-slate-300" />
          {{ field.label }}
        </label>

        <template v-else>
          <label :for="inputId" class="block text-lg font-semibold">
            {{ field.label }}
            <span v-if="range" class="text-base font-normal text-slate-400">({{ range }})</span>
          </label>

          <!-- min/max/required make the browser mark bad values red; the backend still decides -->
          <input
            v-if="field.kind === 'number'"
            :id="inputId"
            v-model="value"
            type="number"
            :min="field.min"
            :max="field.max"
            :step="field.step ?? 'any'"
            required
            :class="[inputClasses, error ? 'border-red-500' : 'border-slate-700 invalid:border-red-500']"
          />

          <select
            v-else-if="field.kind === 'category'"
            :id="inputId"
            v-model="value"
            required
            :class="[inputClasses, error ? 'border-red-500' : 'border-slate-700']"
            class="[&_option]:bg-slate-950"
          >
            <option v-for="option in field.options" :key="option.value" :value="option.value">
              {{ option.label }}
            </option>
          </select>
        </template>

        <p v-if="field.help" class="mt-2 text-sm text-slate-300">{{ field.help }}</p>
        <p v-if="error" class="mt-2 text-sm text-red-400">{{ error }}</p>
      </div>
    </div>
  </div>
</template>
