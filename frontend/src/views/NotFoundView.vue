<script setup>
import { RouterLink } from 'vue-router'
</script>

<template>
  <h1 class="text-3xl font-bold">Page not found</h1>
  <p class="mt-2 text-slate-400">Nothing survived at this address.</p>
  <RouterLink to="/" class="mt-6 inline-block text-slate-300 underline hover:text-white">Back to the games</RouterLink>
</template>
