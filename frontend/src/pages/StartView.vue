<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import { useRouter } from "vue-router";

type Phase = "load" | "expand" | "reveal";
type TypeLine = "head" | "support" | "done";

const headline = "A quiet desk for today's todos and meetings";
const support =
  "Keep the next task, the live notes, and the finished minutes on this machine, then return to the day exactly where it left off.";

const router = useRouter();
const phase = ref<Phase>("load");
const progress = ref(0);
const leaving = ref(false);
const typedHead = ref("");
const typedSupport = ref("");
const typingLine = ref<TypeLine>("head");
let raf = 0;
let expandTimer = 0;
let revealTimer = 0;
let leaveTimer = 0;
let typeTimer = 0;

const countLabel = computed(() => `${String(progress.value).padStart(3, "0")} %`);
const welcome = computed(() => phase.value === "reveal");

function prefersReduce() {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function clearType() {
  window.clearTimeout(typeTimer);
}

function typeInto(source: string, target: typeof typedHead, speed: number, done: () => void) {
  let index = 0;
  const step = () => {
    index += 1;
    target.value = source.slice(0, index);
    if (index < source.length) {
      typeTimer = window.setTimeout(step, speed);
      return;
    }
    done();
  };
  step();
}

function startTyping() {
  clearType();
  if (prefersReduce()) {
    typedHead.value = headline;
    typedSupport.value = support;
    typingLine.value = "done";
    return;
  }
  typedHead.value = "";
  typedSupport.value = "";
  typingLine.value = "head";
  typeInto(headline, typedHead, 38, () => {
    typingLine.value = "support";
    typeInto(support, typedSupport, 18, () => {
      typingLine.value = "done";
    });
  });
}

function revealNow() {
  phase.value = "reveal";
  progress.value = 100;
}

function enterToday() {
  if (leaving.value) return;
  leaving.value = true;
  const wait = prefersReduce() ? 0 : 1280;
  leaveTimer = window.setTimeout(() => {
    router.push("/today");
  }, wait);
}

function skipLoad() {
  if (phase.value === "reveal") return;
  window.cancelAnimationFrame(raf);
  window.clearTimeout(expandTimer);
  window.clearTimeout(revealTimer);
  revealNow();
}

watch(welcome, (ready) => {
  if (ready) startTyping();
});

onMounted(() => {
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
  window.clearTimeout(expandTimer);
  window.clearTimeout(revealTimer);
  window.clearTimeout(leaveTimer);
  clearType();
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
    <div class="start-scene" aria-hidden="true">
      <div class="start-sky"></div>
      <div class="start-aurora"></div>
      <svg class="start-hills" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice">
        <defs>
          <linearGradient id="mist-band" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#dce4d6" stop-opacity="0" />
            <stop offset="50%" stop-color="#dce4d6" stop-opacity="0.26" />
            <stop offset="100%" stop-color="#dce4d6" stop-opacity="0" />
          </linearGradient>
        </defs>
        <g class="ridge ridge-far">
          <path
            class="hill hill-far"
            d="M0 392 C 70 360, 120 250, 210 268 C 290 284, 330 210, 430 236 C 520 260, 590 188, 700 214 C 800 238, 870 196, 980 228 C 1080 258, 1160 214, 1270 246 C 1350 268, 1400 240, 1440 258 L1440 900 L0 900 Z"
          />
        </g>
        <g class="ridge ridge-mid">
          <path
            class="hill hill-mid"
            d="M0 468 C 90 430, 150 390, 250 418 C 340 444, 410 372, 520 404 C 620 434, 700 360, 820 396 C 930 430, 1010 378, 1130 412 C 1230 440, 1320 400, 1440 428 L1440 900 L0 900 Z"
          />
        </g>
        <g class="ridge ridge-forest-far">
          <path
            class="forest forest-far"
            d="M0 556 L22 534 L34 562 L58 498 L72 548 L96 522 L110 568 L138 470 L154 540 L176 512 L190 558 L214 486 L228 536 L250 560 L276 454 L292 528 L314 500 L328 552 L356 476 L372 544 L396 518 L412 564 L440 462 L456 530 L478 506 L494 556 L522 490 L538 542 L560 516 L576 560 L604 448 L620 526 L642 498 L658 550 L686 480 L702 538 L724 512 L740 558 L768 466 L784 532 L806 508 L822 554 L850 484 L866 540 L888 514 L904 560 L932 452 L948 528 L970 500 L986 552 L1014 474 L1030 542 L1052 516 L1068 562 L1096 458 L1112 530 L1134 504 L1150 556 L1178 488 L1194 540 L1216 514 L1232 558 L1260 450 L1276 526 L1298 498 L1314 550 L1342 478 L1358 536 L1380 510 L1396 556 L1422 472 L1440 528 L1440 900 L0 900 Z"
          />
        </g>
        <rect class="mist mist-far" x="0" y="500" width="1440" height="120" fill="url(#mist-band)" />
        <g class="ridge ridge-forest-mid">
          <path
            class="forest forest-mid"
            d="M0 640 L20 604 L32 652 L58 568 L72 636 L98 596 L112 658 L140 540 L156 624 L180 588 L194 650 L222 556 L236 628 L260 600 L276 662 L304 528 L320 616 L344 580 L358 648 L386 552 L400 626 L424 592 L440 656 L468 536 L484 620 L508 584 L524 652 L552 560 L566 630 L590 596 L606 660 L634 524 L650 612 L674 576 L690 646 L718 548 L732 622 L756 588 L772 654 L800 532 L816 616 L840 580 L856 648 L884 556 L898 628 L922 594 L938 660 L966 526 L982 614 L1006 578 L1022 646 L1050 550 L1064 624 L1088 590 L1104 656 L1132 534 L1148 618 L1172 582 L1188 650 L1216 558 L1230 630 L1254 596 L1270 662 L1298 528 L1314 616 L1338 580 L1354 648 L1382 552 L1396 626 L1420 592 L1440 636 L1440 900 L0 900 Z"
          />
        </g>
        <g class="ridge ridge-near">
          <path
            class="forest forest-near"
            d="M0 730 L18 678 L30 746 L56 640 L70 736 L96 690 L110 754 L138 612 L154 724 L178 676 L192 748 L220 628 L234 732 L258 694 L274 758 L302 600 L318 720 L342 668 L358 750 L386 636 L400 738 L424 698 L440 760 L468 608 L484 722 L508 674 L524 752 L552 644 L566 740 L590 700 L606 762 L634 596 L650 718 L674 666 L690 748 L718 632 L732 736 L756 696 L772 760 L800 604 L816 720 L840 672 L856 750 L884 638 L898 738 L922 698 L938 762 L966 592 L982 716 L1006 664 L1022 748 L1050 630 L1064 734 L1088 694 L1104 760 L1132 606 L1148 722 L1172 674 L1188 752 L1216 640 L1230 740 L1254 700 L1270 762 L1298 598 L1314 718 L1338 666 L1354 748 L1382 634 L1396 736 L1420 696 L1440 728 L1440 900 L0 900 Z"
          />
        </g>
        <rect class="mist mist-near" x="0" y="640" width="1440" height="140" fill="url(#mist-band)" />
        <rect class="forest-floor" x="0" y="820" width="1440" height="80" />
      </svg>
      <div class="start-shade"></div>
    </div>

    <div class="start-grid" aria-hidden="true">
      <span class="start-grid-h start-grid-h1"></span>
      <span class="start-grid-h start-grid-h2"></span>
      <span class="start-grid-v start-grid-v1"></span>
      <span class="start-grid-v start-grid-v2"></span>
      <i></i><i></i><i></i><i></i>
    </div>

    <div class="start-copy">
      <h1>
        <span>{{ typedHead }}</span>
        <i v-if="welcome && typingLine === 'head'" class="type-caret" aria-hidden="true">_</i>
      </h1>
      <p>
        <span>{{ typedSupport }}</span>
        <i v-if="welcome && typingLine === 'support'" class="type-caret" aria-hidden="true">_</i>
      </p>
    </div>

    <button
      v-if="welcome"
      class="start-enter"
      :class="{ 'is-on': leaving }"
      type="button"
      aria-label="进入今日办公"
      @click.stop="enterToday"
    >
      <span class="start-enter-line" aria-hidden="true"></span>
    </button>

    <div class="start-wipe" aria-hidden="true">
      <i class="start-wipe-deep"></i>
      <i class="start-wipe-sage"></i>
    </div>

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
          <path
            pathLength="1"
            d="M32 52V28"
            stroke="currentColor"
            stroke-width="2.4"
            stroke-linecap="round"
          />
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
