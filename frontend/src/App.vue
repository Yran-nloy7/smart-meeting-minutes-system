<script setup lang="ts">
import { computed } from "vue";
import { useRoute } from "vue-router";
import DeskView from "./pages/DeskView.vue";
import StartView from "./pages/StartView.vue";

const route = useRoute();
const isStart = computed(() => route.path === "/");
</script>

<template>
  <div v-if="isStart" class="home-flow">
    <StartView />
    <div id="today-desk" class="app-shell desk-app">
      <DeskView />
    </div>
  </div>
  <div v-else class="app-shell desk-app">
    <RouterView />
  </div>
</template>
