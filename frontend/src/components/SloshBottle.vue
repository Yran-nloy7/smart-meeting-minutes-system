<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";

const level = ref(0.18);
const manual = ref(false);
const dragging = ref(false);
const tilt = ref(0);
const bottle = ref<HTMLElement | null>(null);
let timer = 0;
let started = Date.now();

const fill = computed(() => Math.round(level.value * 100));

function persist() {
  localStorage.setItem(
    "desk-slosh",
    JSON.stringify({
      level: level.value,
      manual: manual.value,
      started,
      day: new Date().toDateString(),
    }),
  );
}

function naturalLevel() {
  const minutes = (Date.now() - started) / 60000;
  return Math.min(0.96, 0.16 + minutes / 480);
}

function tick() {
  if (manual.value || dragging.value) return;
  level.value = naturalLevel();
  persist();
}

function setFromPointer(event: PointerEvent) {
  const box = bottle.value?.getBoundingClientRect();
  if (!box) return;
  const next = 1 - (event.clientY - box.top) / box.height;
  level.value = Math.min(0.98, Math.max(0.06, next));
  tilt.value = Math.max(-10, Math.min(10, (event.clientX - (box.left + box.width / 2)) / 4));
  manual.value = true;
}

function onDown(event: PointerEvent) {
  dragging.value = true;
  try {
    bottle.value?.setPointerCapture(event.pointerId);
  } catch {
    /* ignore capture failures */
  }
  setFromPointer(event);
}

function onMove(event: PointerEvent) {
  if (!dragging.value) return;
  setFromPointer(event);
}

function onUp() {
  dragging.value = false;
  tilt.value = 0;
  persist();
}

function resumeAuto() {
  manual.value = false;
  started = Date.now() - (level.value - 0.16) * 480 * 60000;
  tick();
}

onMounted(() => {
  const raw = localStorage.getItem("desk-slosh");
  if (raw) {
    try {
      const parsed = JSON.parse(raw) as { level?: number; manual?: boolean; started?: number; day?: string };
      if (parsed.day === new Date().toDateString()) {
        level.value = parsed.level ?? 0.18;
        manual.value = Boolean(parsed.manual);
        started = parsed.started ?? Date.now();
      } else {
        started = Date.now();
        level.value = 0.16;
      }
    } catch {
      started = Date.now();
    }
  } else {
    started = Date.now();
  }
  tick();
  timer = window.setInterval(tick, 15000);
});

onBeforeUnmount(() => {
  window.clearInterval(timer);
  persist();
});
</script>

<template>
  <article class="widget slosh-card magic-card">
    <div
      ref="bottle"
      class="slosh-bottle"
      :class="{ dragging }"
      role="slider"
      :aria-valuenow="fill"
      aria-valuemin="6"
      aria-valuemax="98"
      aria-label="能量"
      @pointerdown="onDown"
      @pointermove="onMove"
      @pointerup="onUp"
      @pointercancel="onUp"
    >
      <i class="slosh-liquid" :style="{ height: `${fill}%`, transform: `rotate(${tilt}deg)` }">
        <b></b>
      </i>
    </div>
    <div class="widget-copy">
      <strong>{{ fill }}%</strong>
      <span>{{ manual ? "已手动调节" : "随在线时间累积" }}</span>
      <button v-if="manual" class="text-link" type="button" @click="resumeAuto">恢复自然累积</button>
    </div>
  </article>
</template>
