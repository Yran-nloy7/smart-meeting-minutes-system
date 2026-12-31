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
  <article class="bento-card bento-glow seed-card tone-seed">
    <svg class="bento-waves" viewBox="0 0 240 120" aria-hidden="true">
      <path d="M0 42 C 40 18, 80 58, 120 34 C 160 12, 200 48, 240 28 L240 0 L0 0 Z" />
      <path d="M0 68 C 50 40, 90 82, 140 56 C 180 36, 210 70, 240 50 L240 0 L0 0 Z" />
    </svg>
    <button class="bento-art seed-art" type="button" @click="waterSeed">
      <svg viewBox="0 0 120 120" aria-hidden="true">
        <ellipse cx="60" cy="96" rx="28" ry="8" fill="rgba(21,33,28,0.28)" />
        <path d="M60 92V58" stroke="#dce4dc" stroke-width="3" stroke-linecap="round" />
        <path
          v-if="seed.growth >= 2"
          d="M58 70c-12 1-20-7-21-20 14-1 21 8 21 20Z"
          fill="#8eaa90"
        />
        <path
          v-if="seed.growth >= 5"
          d="M62 64c12 0 20-8 20-21-14 0-20 9-20 21Z"
          fill="#c5d7b8"
        />
        <circle v-if="seed.growth < 2" cx="60" cy="86" r="8" fill="#c4b48a" />
      </svg>
      <span>{{ hint }}</span>
    </button>
    <div class="bento-copy">
      <h2>种子养育</h2>
      <p>点一下浇水，看着它慢慢长高。</p>
    </div>
  </article>
</template>
