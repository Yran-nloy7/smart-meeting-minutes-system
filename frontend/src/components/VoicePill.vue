<script setup lang="ts">
import { computed } from "vue";

const props = defineProps<{
  active: boolean;
  elapsed?: number;
  label?: string;
}>();

const emit = defineEmits<{ press: [] }>();

const time = computed(() => {
  const value = props.elapsed ?? 0;
  const minutes = String(Math.floor(value / 60)).padStart(2, "0");
  const seconds = String(value % 60).padStart(2, "0");
  return `${minutes}:${seconds}`;
});
</script>

<template>
  <button class="voice-pill" :class="{ live: active }" type="button" @click="emit('press')">
    <span class="voice-mic" aria-hidden="true">
      <i></i>
    </span>
    <span class="voice-wave" aria-hidden="true">
      <b v-for="n in 7" :key="n" :style="{ '--d': `${n * 80}ms` }"></b>
    </span>
    <span class="voice-copy">
      <strong>{{ active ? time : label || "开始记录" }}</strong>
      <em>{{ active ? "正在听" : "点一下开始" }}</em>
    </span>
  </button>
</template>
