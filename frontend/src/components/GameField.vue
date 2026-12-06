<script setup>
// One input of the play form, chosen by the field's kind as described in the game schema:
//   number   -> <input type="number"> with min / max / step
//   category -> <select> that shows the labels and holds the values
//   boolean  -> checkbox
import { computed } from 'vue'

const props = defineProps({
  field: { type: Object, required: true },
  error: { type: String, default: null }, // message from the backend's 422 answer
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

const inputClasses =
  'mt-1 block w-full rounded-md border bg-slate-900 px-3 py-2 text-slate-100 focus:outline-none focus:ring-2 focus:ring-slate-400'
</script>

<template>
  <div>
    <label v-if="field.kind === 'boolean'" class="flex items-center gap-2 text-sm font-medium">
      <input v-model="value" type="checkbox" class="size-4 accent-slate-300" />
      {{ field.label }}
    </label>

    <template v-else>
      <label :for="inputId" class="block text-sm font-medium">
        {{ field.label }}
        <span v-if="range" class="font-normal text-slate-500">({{ range }})</span>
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
      >
        <option v-for="option in field.options" :key="option.value" :value="option.value">
          {{ option.label }}
        </option>
      </select>
    </template>

    <p v-if="field.help" class="mt-1 text-xs text-slate-400">{{ field.help }}</p>
    <p v-if="error" class="mt-1 text-sm text-red-400">{{ error }}</p>
  </div>
</template>
