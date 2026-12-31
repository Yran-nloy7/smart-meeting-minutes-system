<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";

const WORK = 25 * 60;
const REST = 5 * 60;

const mode = ref<"work" | "rest">("work");
const running = ref(false);
const left = ref(WORK);
let timer = 0;
let lastTick = 0;

const total = computed(() => (mode.value === "work" ? WORK : REST));
const progress = computed(() => 1 - left.value / total.value);
const label = computed(() => {
  const minutes = String(Math.floor(left.value / 60)).padStart(2, "0");
  const seconds = String(left.value % 60).padStart(2, "0");
  return `${minutes}:${seconds}`;
});

function persist() {
  localStorage.setItem(
    "desk-pomo",
    JSON.stringify({ mode: mode.value, left: left.value, day: new Date().toDateString() }),
  );
}

function tick() {
  const now = Date.now();
  const delta = Math.max(1, Math.round((now - lastTick) / 1000));
  lastTick = now;
  left.value = Math.max(0, left.value - delta);
  if (left.value === 0) {
    running.value = false;
    window.clearInterval(timer);
    timer = 0;
    mode.value = mode.value === "work" ? "rest" : "work";
    left.value = mode.value === "work" ? WORK : REST;
  }
  persist();
}

function toggle() {
  if (running.value) {
    running.value = false;
    window.clearInterval(timer);
    timer = 0;
    persist();
    return;
  }
  running.value = true;
  lastTick = Date.now();
  timer = window.setInterval(tick, 1000);
}

function reset() {
  running.value = false;
  window.clearInterval(timer);
  timer = 0;
  mode.value = "work";
  left.value = WORK;
  persist();
}

onMounted(() => {
  const raw = localStorage.getItem("desk-pomo");
  if (!raw) return;
  try {
    const parsed = JSON.parse(raw) as { mode?: "work" | "rest"; left?: number; day?: string };
    if (parsed.day === new Date().toDateString()) {
      mode.value = parsed.mode === "rest" ? "rest" : "work";
      left.value = parsed.left ?? WORK;
    }
  } catch {
    left.value = WORK;
  }
});

onBeforeUnmount(() => {
  window.clearInterval(timer);
  persist();
});
</script>

<template>
  <article class="widget pomo-card magic-card">
    <div class="pomo-ring" :style="{ '--p': String(progress) }">
      <strong>{{ label }}</strong>
      <span>{{ mode === "work" ? "专注" : "休息" }}</span>
    </div>
    <div class="pomo-actions">
      <button class="text-link" type="button" @click="toggle">{{ running ? "暂停" : "开始" }}</button>
      <button class="text-link" type="button" @click="reset">重来</button>
    </div>
    <div class="bento-meta">
      <strong>番茄钟</strong>
      <span>二十五分钟专注，五分钟休息</span>
    </div>
  </article>
</template>
