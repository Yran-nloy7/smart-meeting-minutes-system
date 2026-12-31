<script setup lang="ts">
import { computed } from "vue";
import { useRoute } from "vue-router";

const route = useRoute();
const isStart = computed(() => route.path === "/");
</script>

<template>
  <RouterView v-if="isStart" />
  <div v-else class="app-shell">
    <RouterView />
  </div>
</template>
