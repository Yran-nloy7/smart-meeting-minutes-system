<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import { useRouter } from "vue-router";

type Phase = "load" | "expand" | "reveal";

const lines = ["今天从", "哪里开始？"];
const support = "待办、会议和纪要都留在这台电脑。开会、记下、回头看，都在本机完成。";

const router = useRouter();
const phase = ref<Phase>("load");
const progress = ref(0);
const leaving = ref(false);
const filled = ref(0);
let raf = 0;
let expandTimer = 0;
let revealTimer = 0;
let fillTimer = 0;
let scrollRaf = 0;
let deskObserver: IntersectionObserver | null = null;

const countLabel = computed(() => `${String(progress.value).padStart(3, "0")} %`);
const welcome = computed(() => phase.value === "reveal");
const words = computed(() => `${lines.join("")}${support}`.split(""));
const lineOffsets = computed(() => {
  const offsets = [0];
  for (const line of lines) offsets.push(offsets[offsets.length - 1] + line.length);
  return offsets;
});

function prefersReduce() {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function revealNow() {
  phase.value = "reveal";
  progress.value = 100;
}

function fillWords() {
  window.clearTimeout(fillTimer);
  if (prefersReduce()) {
    filled.value = words.value.length;
    return;
  }
  filled.value = 0;
  const step = () => {
    filled.value += 1;
    if (filled.value < words.value.length) {
      fillTimer = window.setTimeout(step, 42);
    }
  };
  fillTimer = window.setTimeout(step, 180);
}

function easeInOut(t: number) {
  return t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
}

function smoothScrollTo(targetY: number, duration: number) {
  return new Promise<void>((resolve) => {
    const startY = window.scrollY;
    const distance = targetY - startY;
    const started = performance.now();

    const tick = (now: number) => {
      const t = Math.min(1, (now - started) / duration);
      window.scrollTo(0, startY + distance * easeInOut(t));
      if (t < 1) {
        scrollRaf = window.requestAnimationFrame(tick);
        return;
      }
      resolve();
    };

    scrollRaf = window.requestAnimationFrame(tick);
  });
}

async function enterToday() {
  if (leaving.value || !welcome.value) return;
  leaving.value = true;
  const desk = document.getElementById("today-desk");
  if (!desk || prefersReduce()) {
    await router.push("/today");
    window.scrollTo(0, 0);
    return;
  }
  desk.classList.add("is-settled");
  await smoothScrollTo(desk.offsetTop, 1280);
  await router.replace("/today");
  window.scrollTo(0, 0);
}

function skipLoad() {
  if (phase.value === "reveal") return;
  window.cancelAnimationFrame(raf);
  window.clearTimeout(expandTimer);
  window.clearTimeout(revealTimer);
  revealNow();
}

watch(welcome, (ready) => {
  document.body.style.overflow = ready ? "" : "hidden";
  if (ready) fillWords();
});

onMounted(() => {
  document.body.style.overflow = "hidden";
  const desk = document.getElementById("today-desk");
  if (desk) {
    deskObserver = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting && entry.intersectionRatio > 0.28)) {
          desk.classList.add("is-settled");
        }
      },
      { threshold: [0.28, 0.5] },
    );
    deskObserver.observe(desk);
  }

  if (prefersReduce()) {
    revealNow();
    return;
  }

  const started = performance.now();
  const duration = 2200;

  const tick = (now: number) => {
    const t = Math.min(1, (now - started) / duration);
    const eased = 1 - (1 - t) ** 3;
    progress.value = Math.round(eased * 100);
    if (t < 1) {
      raf = window.requestAnimationFrame(tick);
      return;
    }
    progress.value = 100;
    expandTimer = window.setTimeout(() => {
      phase.value = "expand";
    }, 220);
    revealTimer = window.setTimeout(() => {
      phase.value = "reveal";
    }, 860);
  };

  raf = window.requestAnimationFrame(tick);
});

onUnmounted(() => {
  window.cancelAnimationFrame(raf);
  window.cancelAnimationFrame(scrollRaf);
  window.clearTimeout(expandTimer);
  window.clearTimeout(revealTimer);
  window.clearTimeout(fillTimer);
  deskObserver?.disconnect();
  document.body.style.overflow = "";
});
</script>

<template>
  <main
    class="start"
    :class="{
      'is-load': phase === 'load',
      'is-expand': phase === 'expand',
      'is-welcome': welcome,
      'is-leaving': leaving,
    }"
    @click="skipLoad"
  >
    <div class="start-stage">
      <div class="start-copy">
        <h1>
          <span
            v-for="(line, lineIndex) in lines"
            :key="line"
            class="start-line"
          >
            <span
              v-for="(char, charIndex) in line.split('')"
              :key="`${line}-${charIndex}`"
              class="start-char"
              :class="{ on: filled > lineOffsets[lineIndex] + charIndex }"
            >{{ char }}</span>
          </span>
        </h1>
        <p>
          <span
            v-for="(char, index) in support.split('')"
            :key="`s-${index}`"
            class="start-char"
            :class="{ on: filled > lineOffsets[lines.length] + index }"
          >{{ char }}</span>
        </p>
        <button
          v-if="welcome"
          class="start-cta"
          type="button"
          @click.stop="enterToday"
        >
          进入今日办公
          <span aria-hidden="true">→</span>
        </button>
      </div>

      <div class="start-docs" aria-hidden="true">
        <article class="start-doc start-doc-back">
          <span>本机</span>
          <strong>会议纪要</strong>
          <em>字幕确认后留在这台电脑</em>
        </article>
        <article class="start-doc start-doc-front">
          <span>今日</span>
          <strong>待办清单</strong>
          <em>写下、完成、延期都在这里</em>
        </article>
      </div>
    </div>

    <button
      v-if="welcome"
      class="start-enter"
      :class="{ 'is-on': leaving }"
      type="button"
      aria-label="下滑进入今日办公"
      @click.stop="enterToday"
    >
      <svg viewBox="0 0 64 64" aria-hidden="true">
        <path d="M32 46V28" />
        <path d="M31 34c-8 1-14-5-15-14 10-1 15 5 15 14Z" />
        <path d="M33 31c8 0 14-5 14-14-10 0-14 6-14 14Z" />
      </svg>
    </button>

    <div class="loader" aria-hidden="true">
      <span class="loader-line loader-line-h loader-line-h1"></span>
      <span class="loader-line loader-line-h loader-line-h2"></span>
      <span class="loader-line loader-line-v loader-line-v1"></span>
      <span class="loader-line loader-line-v loader-line-v2"></span>
      <div class="loader-dots">
        <i></i><i></i><i></i><i></i>
      </div>
      <div class="start-mark">
        <svg width="72" height="72" viewBox="0 0 64 64" fill="none">
          <path pathLength="1" d="M32 52V28" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" />
          <path
            pathLength="1"
            d="M31 36c-9 1-16-5-17-16 11-1 17 6 17 16Z"
            stroke="currentColor"
            stroke-width="2.4"
            stroke-linejoin="round"
          />
          <path
            pathLength="1"
            d="M33 32c9 0 16-6 16-17-11 0-16 7-16 17Z"
            stroke="currentColor"
            stroke-width="2.4"
            stroke-linejoin="round"
          />
        </svg>
      </div>
      <p class="loader-count">{{ countLabel }}</p>
    </div>
  </main>
</template>
