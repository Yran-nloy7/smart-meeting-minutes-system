<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";

const WORK = 25 * 60;
const REST = 5 * 60;

const mode = ref<"work" | "rest">("work");
const running = ref(false);
const left = ref(WORK);
const filledToday = ref(0);
let timer = 0;
let lastTick = 0;

const total = computed(() => (mode.value === "work" ? WORK : REST));
const fill = computed(() => 1 - left.value / total.value);
const label = computed(() => {
  const minutes = String(Math.floor(left.value / 60)).padStart(2, "0");
  const seconds = String(left.value % 60).padStart(2, "0");
  return `${minutes}:${seconds}`;
});

function persist() {
  localStorage.setItem(
    "desk-energy",
    JSON.stringify({
      mode: mode.value,
      left: left.value,
      filledToday: filledToday.value,
      day: new Date().toDateString(),
    }),
  );
}

function tick() {
  const now = Date.now();
  const delta = Math.max(1, Math.round((now - lastTick) / 1000));
  lastTick = now;
  left.value = Math.max(0, left.value - delta);
  if (mode.value === "work") filledToday.value += delta;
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
  const raw = localStorage.getItem("desk-energy");
  if (!raw) return;
  try {
    const parsed = JSON.parse(raw) as {
      mode?: "work" | "rest";
      left?: number;
      filledToday?: number;
      day?: string;
    };
    if (parsed.day === new Date().toDateString()) {
      mode.value = parsed.mode === "rest" ? "rest" : "work";
      left.value = parsed.left ?? WORK;
      filledToday.value = parsed.filledToday ?? 0;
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
  <article class="bento-card bento-glow energy-card tone-energy">
    <svg class="bento-waves" viewBox="0 0 240 120" aria-hidden="true">
      <path d="M0 42 C 40 18, 80 58, 120 34 C 160 12, 200 48, 240 28 L240 0 L0 0 Z" />
      <path d="M0 68 C 50 40, 90 82, 140 56 C 180 36, 210 70, 240 50 L240 0 L0 0 Z" />
    </svg>
    <div class="bento-art energy-art">
      <div class="bottle" aria-hidden="true">
        <i :style="{ transform: `scaleY(${fill})` }"></i>
      </div>
      <div>
        <strong>{{ label }}</strong>
        <span>{{ mode === "work" ? "专注" : "休息" }} · 今日 {{ Math.floor(filledToday / 60) }} 分钟</span>
      </div>
    </div>
    <div class="bento-copy">
      <h2>能量瓶</h2>
      <p>记下这段工作时长，满一瓶就休息一会儿。</p>
    </div>
    <div class="energy-actions">
      <button class="btn btn-sage" type="button" @click="toggle">{{ running ? "暂停" : "开始" }}</button>
      <button class="btn btn-ghost" type="button" @click="reset">重来</button>
    </div>
  </article>
</template>
