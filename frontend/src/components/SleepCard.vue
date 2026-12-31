<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

type SleepState = {
  hours: number;
  deep: number;
  quality: number;
  week: number[];
};

const sleep = ref<SleepState>({
  hours: 7.5,
  deep: 1.2,
  quality: 78,
  week: [6.2, 7.1, 6.8, 7.4, 7.0, 8.1, 7.5],
});
const editing = ref(false);
const draftHours = ref("7.5");

const hourLabel = computed(() => {
  const whole = Math.floor(sleep.value.hours);
  const minutes = Math.round((sleep.value.hours - whole) * 60);
  return `${whole}h ${String(minutes).padStart(2, "0")}m`;
});
const deepLabel = computed(() => {
  const whole = Math.floor(sleep.value.deep);
  const minutes = Math.round((sleep.value.deep - whole) * 60);
  return `${whole}h ${String(minutes).padStart(2, "0")}m`;
});

const points = computed(() => {
  const values = sleep.value.week;
  const max = Math.max(...values, 8);
  return values
    .map((value, index) => {
      const x = 8 + index * 28;
      const y = 54 - (value / max) * 42;
      return `${x},${y}`;
    })
    .join(" ");
});

function persist() {
  localStorage.setItem("desk-sleep", JSON.stringify(sleep.value));
}

function save() {
  const hours = Math.min(12, Math.max(3, Number(draftHours.value) || 7));
  const week = [...sleep.value.week.slice(1), hours];
  sleep.value = {
    hours,
    deep: Math.round(hours * 0.18 * 10) / 10,
    quality: Math.min(96, Math.round(58 + hours * 4)),
    week,
  };
  editing.value = false;
  persist();
}

onMounted(() => {
  const raw = localStorage.getItem("desk-sleep");
  if (!raw) return;
  try {
    const parsed = JSON.parse(raw) as SleepState;
    if (parsed.week?.length === 7) sleep.value = parsed;
  } catch {
    persist();
  }
});
</script>

<template>
  <article class="widget sleep-card magic-card">
    <div class="sleep-metrics">
      <div>
        <strong>{{ hourLabel }}</strong>
        <span>睡眠</span>
      </div>
      <div>
        <strong>{{ deepLabel }}</strong>
        <span>深睡</span>
      </div>
      <div>
        <strong>{{ sleep.quality }}</strong>
        <span>质量</span>
      </div>
    </div>
    <svg class="sleep-chart" viewBox="0 0 184 64" aria-hidden="true">
      <polyline :points="points" fill="none" />
    </svg>
    <form v-if="editing" class="sleep-form" @submit.prevent="save">
      <input v-model="draftHours" type="number" min="3" max="12" step="0.5" />
      <button class="text-link" type="submit">记下</button>
    </form>
    <button v-else class="text-link" type="button" @click="editing = true; draftHours = String(sleep.hours)">
      记下昨晚
    </button>
    <div class="bento-meta">
      <strong>睡眠</strong>
      <span>记下昨晚，看这一周</span>
    </div>
  </article>
</template>
