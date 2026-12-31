<script setup lang="ts">
defineProps<{ checked: boolean }>();
const emit = defineEmits<{ toggle: [] }>();
</script>

<template>
  <button class="spring-check" :class="{ on: checked }" type="button" :aria-pressed="checked" @click="emit('toggle')">
    <span class="spring-box">
      <svg viewBox="0 0 16 16" aria-hidden="true">
        <path d="M3.5 8.2 6.4 11l6.1-6.4" />
      </svg>
    </span>
  </button>
</template>
