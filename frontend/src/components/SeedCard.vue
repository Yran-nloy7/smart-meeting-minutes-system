<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

type SeedState = {
  water: number;
  growth: number;
};

const seed = ref<SeedState>({ water: 1, growth: 0 });

const stage = computed(() => {
  if (seed.value.growth >= 8) return "成苗";
  if (seed.value.growth >= 5) return "抽叶";
  if (seed.value.growth >= 2) return "破土";
  return "种子";
});

const hint = computed(() => {
  if (seed.value.water <= 0) return "土干了，点一下浇水";
  return `水分 ${seed.value.water} · ${stage.value}`;
});

function persist() {
  localStorage.setItem("desk-seed", JSON.stringify(seed.value));
}

function waterSeed() {
  seed.value = {
    water: Math.min(5, seed.value.water + 1),
    growth: Math.min(10, seed.value.growth + (seed.value.water > 0 ? 1 : 0)),
  };
  persist();
}

onMounted(() => {
  const raw = localStorage.getItem("desk-seed");
  if (!raw) return;
  try {
    const parsed = JSON.parse(raw) as SeedState;
    seed.value = {
      water: Math.max(0, Math.min(5, parsed.water ?? 1)),
      growth: Math.max(0, Math.min(10, parsed.growth ?? 0)),
    };
  } catch {
    seed.value = { water: 1, growth: 0 };
  }
});
</script>

<template>
  <article class="widget seed-card magic-card">
    <button class="seed-art" type="button" @click="waterSeed">
      <svg viewBox="0 0 120 120" aria-hidden="true">
        <ellipse cx="60" cy="96" rx="28" ry="8" fill="rgba(17,17,17,0.08)" />
        <path d="M60 92V58" stroke="#111111" stroke-width="3" stroke-linecap="round" />
        <path
          v-if="seed.growth >= 2"
          d="M58 70c-12 1-20-7-21-20 14-1 21 8 21 20Z"
          fill="#6b6b6b"
        />
        <path
          v-if="seed.growth >= 5"
          d="M62 64c12 0 20-8 20-21-14 0-20 9-20 21Z"
          fill="#111111"
        />
        <circle v-if="seed.growth < 2" cx="60" cy="86" r="8" fill="#6b6b6b" />
      </svg>
      <span>{{ hint }}</span>
    </button>
  </article>
</template>
