<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";

defineProps<{
  current: number;
}>();

const emit = defineEmits<{
  select: [step: number];
}>();

const items = [
  { id: 1, label: "会议", mark: "会" },
  { id: 2, label: "待办", mark: "待" },
  { id: 3, label: "纪要", mark: "记" },
  { id: 4, label: "我的", mark: "我" },
  { id: 5, label: "种子", mark: "种" },
];

const now = ref(new Date());
let clock = 0;

const timeLabel = computed(() =>
  now.value.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit", hour12: false }),
);

function pick(step: number) {
  emit("select", step);
}

onMounted(() => {
  clock = window.setInterval(() => {
    now.value = new Date();
  }, 1000);
});

onBeforeUnmount(() => {
  window.clearInterval(clock);
});
</script>

<template>
  <aside class="mood-pane">
    <div class="mood-status">
      <span>{{ timeLabel }}</span>
      <span>本机</span>
    </div>
    <div class="mood-copy">
      <h1>今天从<br />哪里开始？</h1>
      <div class="mood-row">
        <button
          v-for="item in items"
          :key="item.id"
          class="mood-dot"
          :class="{ on: current === item.id || (item.id === 5 && current === 5) }"
          type="button"
          @click="pick(item.id)"
        >
          <i>{{ item.mark }}</i>
          <span>{{ item.label }}</span>
        </button>
      </div>
    </div>
  </aside>
</template>
