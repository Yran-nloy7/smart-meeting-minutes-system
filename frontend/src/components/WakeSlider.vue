<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";

const props = defineProps<{ src: string }>();

const audio = ref<HTMLAudioElement | null>(null);
const playing = ref(false);
const current = ref(0);
const duration = ref(0);
const track = ref<HTMLElement | null>(null);

const bars = computed(() =>
  Array.from({ length: 36 }, (_, index) => 18 + ((index * 17) % 28) + (index % 5) * 4),
);
const progress = computed(() => (duration.value ? current.value / duration.value : 0));
const label = computed(() => {
  const format = (value: number) => {
    const minutes = Math.floor(value / 60);
    const seconds = Math.floor(value % 60);
    return `${minutes}:${String(seconds).padStart(2, "0")}`;
  };
  return `${format(current.value)} / ${format(duration.value)}`;
});

function sync() {
  if (!audio.value) return;
  current.value = audio.value.currentTime;
  duration.value = audio.value.duration || 0;
  playing.value = !audio.value.paused;
}

async function toggle() {
  if (!audio.value) return;
  if (audio.value.paused) await audio.value.play();
  else audio.value.pause();
  sync();
}

function seek(event: PointerEvent) {
  const box = track.value?.getBoundingClientRect();
  if (!box || !audio.value || !duration.value) return;
  const ratio = Math.min(1, Math.max(0, (event.clientX - box.left) / box.width));
  audio.value.currentTime = ratio * duration.value;
  sync();
}

function onDown(event: PointerEvent) {
  try {
    track.value?.setPointerCapture(event.pointerId);
  } catch {
    /* ignore capture failures */
  }
  seek(event);
}

watch(
  () => props.src,
  () => {
    playing.value = false;
    current.value = 0;
  },
);

onMounted(() => {
  audio.value?.addEventListener("timeupdate", sync);
  audio.value?.addEventListener("loadedmetadata", sync);
  audio.value?.addEventListener("ended", sync);
});

onBeforeUnmount(() => {
  audio.value?.pause();
});
</script>

<template>
  <div class="wake-slider">
    <audio ref="audio" :src="src" preload="metadata"></audio>
    <button class="wake-play" type="button" @click="toggle">{{ playing ? "暂停" : "播放" }}</button>
    <div ref="track" class="wake-track" @pointerdown="onDown" @pointermove="(event) => event.buttons && seek(event)">
      <i
        v-for="(height, index) in bars"
        :key="index"
        :class="{ on: index / bars.length <= progress }"
        :style="{ height: `${height}px` }"
      ></i>
    </div>
    <span>{{ label }}</span>
  </div>
</template>
