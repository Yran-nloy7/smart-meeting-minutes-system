<script setup lang="ts">
import { onBeforeUnmount, ref } from "vue";

const props = defineProps<{
  pinned?: boolean;
}>();

const emit = defineEmits<{
  open: [];
  pin: [];
  rename: [];
  remove: [];
  reorder: [];
}>();

const offset = ref(0);
const openActions = ref(false);
const dragging = ref(false);
let startX = 0;
let startY = 0;
let pressTimer = 0;
let longPressed = false;

function clearPress() {
  window.clearTimeout(pressTimer);
  pressTimer = 0;
}

function onDown(event: PointerEvent) {
  startX = event.clientX;
  startY = event.clientY;
  dragging.value = true;
  longPressed = false;
  pressTimer = window.setTimeout(() => {
    longPressed = true;
    emit("reorder");
  }, 480);
  try {
    (event.currentTarget as HTMLElement).setPointerCapture(event.pointerId);
  } catch {
    /* synthetic or already released pointers can skip capture */
  }
}

function onMove(event: PointerEvent) {
  if (!dragging.value) return;
  const dx = event.clientX - startX;
  const dy = event.clientY - startY;
  if (Math.abs(dx) > 8 || Math.abs(dy) > 8) clearPress();
  if (Math.abs(dy) > Math.abs(dx) && Math.abs(dy) > 12) return;
  const base = openActions.value ? -216 : 0;
  offset.value = Math.min(0, Math.max(-216, base + dx));
}

function onUp() {
  clearPress();
  dragging.value = false;
  if (longPressed) return;
  if (offset.value < -72) {
    openActions.value = true;
    offset.value = -216;
    return;
  }
  if (openActions.value && offset.value > -150) {
    openActions.value = false;
    offset.value = 0;
    return;
  }
  openActions.value = false;
  offset.value = 0;
  emit("open");
}

onBeforeUnmount(clearPress);
</script>

<template>
  <div class="swipe-row" :class="{ pinned: props.pinned, open: openActions }">
    <div class="swipe-actions">
      <button type="button" :tabindex="openActions ? 0 : -1" @click="emit('pin')">{{ pinned ? "取消" : "置顶" }}</button>
      <button type="button" :tabindex="openActions ? 0 : -1" @click="emit('rename')">重命名</button>
      <button type="button" class="danger" :tabindex="openActions ? 0 : -1" @click="emit('remove')">删除</button>
    </div>
    <div
      class="swipe-front"
      role="button"
      tabindex="0"
      :style="{ transform: `translateX(${offset}px)` }"
      @pointerdown="onDown"
      @pointermove="onMove"
      @pointerup="onUp"
      @pointercancel="onUp"
      @keydown.enter.prevent="emit('open')"
    >
      <slot />
    </div>
  </div>
</template>
