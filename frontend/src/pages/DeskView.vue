<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import DetailPane from "../components/DetailPane.vue";
import EnergyBottle from "../components/EnergyBottle.vue";
import LivePane from "../components/LivePane.vue";
import SeedCard from "../components/SeedCard.vue";
import WeatherCard from "../components/WeatherCard.vue";
import { useBentoGlow } from "../composables/useBentoGlow";
import { api, formatDay, statusLabel } from "../api";
import type { Health, Hotword, Meeting, Todo, Transcript } from "../types";

const steps = [
  { id: 1, label: "会议" },
  { id: 2, label: "待办清单" },
  { id: 3, label: "纪要总结" },
  { id: 4, label: "我的" },
];

const route = useRoute();
const router = useRouter();
const current = ref(1);
const direction = ref(1);
const meetings = ref<Meeting[]>([]);
const todos = ref<Todo[]>([]);
const health = ref<Health | null>(null);
const hotwords = ref<Hotword[]>([]);
const transcripts = ref<Transcript[]>([]);
const selectedMinutes = ref<number | null>(null);
const meetingTitle = ref("");
const todoTitle = ref("");
const word = ref("");
const filter = ref<"open" | "done" | "all">("open");
const error = ref("");
const creating = ref(false);
const headerEl = ref<HTMLElement | null>(null);
const frameEl = ref<HTMLElement | null>(null);
const glider = ref({ x: 0, w: 0 });
useBentoGlow(frameEl);

const liveId = computed(() => {
  const id = Number(route.query.live);
  return Number.isFinite(id) && id > 0 ? id : null;
});
const detailId = computed(() => {
  const id = Number(route.query.meeting);
  return Number.isFinite(id) && id > 0 ? id : null;
});

const openTodos = computed(() => todos.value.filter((item) => !item.done));
const visibleTodos = computed(() => {
  if (filter.value === "open") return todos.value.filter((item) => !item.done);
  if (filter.value === "done") return todos.value.filter((item) => item.done);
  return todos.value;
});
const finishedMeetings = computed(() => meetings.value.filter((item) => item.status === "stopped"));
const minutesText = computed(() => transcripts.value.map((item) => item.text).join(""));
const minutesSummary = computed(() => {
  if (!minutesText.value) return "这场会还没有可总结的句子。";
  return minutesText.value.length > 90 ? `${minutesText.value.slice(0, 90)}…` : minutesText.value;
});

function stepFromRoute() {
  if (route.query.live) return 1;
  if (route.query.meeting) return 3;
  const raw = Number(route.query.step);
  if (raw >= 1 && raw <= 4) return raw;
  if (route.path === "/todos") return 2;
  if (route.path === "/meetings") return 1;
  if (route.path === "/settings") return 4;
  if (route.path === "/minutes") return 3;
  return 1;
}

async function load() {
  error.value = "";
  try {
    const [meetingList, todoList, healthInfo, hotwordList] = await Promise.all([
      api.listMeetings(),
      api.listTodos(),
      api.health(),
      api.listHotwords(),
    ]);
    meetings.value = meetingList;
    todos.value = todoList;
    health.value = healthInfo;
    hotwords.value = hotwordList;
    if (!selectedMinutes.value && finishedMeetings.value[0]) {
      await openMinutes(finishedMeetings.value[0].id);
    }
  } catch (err) {
    error.value = err instanceof Error ? err.message : "无法读取本机数据";
  }
}

async function openMinutes(id: number) {
  selectedMinutes.value = id;
  transcripts.value = await api.listTranscripts(id);
}

async function createMeeting() {
  const nextTitle = meetingTitle.value.trim();
  if (!nextTitle) {
    error.value = "先写一个会议标题";
    return;
  }
  creating.value = true;
  error.value = "";
  try {
    const meeting = await api.createMeeting(nextTitle);
    await api.startMeeting(meeting.id);
    meetingTitle.value = "";
    await load();
    await router.replace({ path: "/today", query: { step: "1", live: String(meeting.id) } });
  } catch (err) {
    error.value = err instanceof Error ? err.message : "创建会议失败";
  } finally {
    creating.value = false;
  }
}

async function addTodo() {
  const next = todoTitle.value.trim();
  if (!next) return;
  try {
    await api.createTodo(next);
    todoTitle.value = "";
    await load();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "待办添加失败";
  }
}

async function toggleTodo(todo: Todo) {
  await api.updateTodo(todo.id, { done: !todo.done });
  await load();
}

async function removeTodo(id: number) {
  await api.deleteTodo(id);
  await load();
}

async function addHotword() {
  const next = word.value.trim();
  if (!next) return;
  try {
    await api.createHotword(next);
    word.value = "";
    await load();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "热词添加失败";
  }
}

async function removeHotword(id: number) {
  await api.deleteHotword(id);
  await load();
}

function go(step: number) {
  const next = Math.min(4, Math.max(1, step));
  direction.value = next >= current.value ? 1 : -1;
  current.value = next;
  void router.replace({ path: "/today", query: { step: String(next) } });
}

function openMeeting(meeting: Meeting) {
  if (meeting.status === "recording") {
    void router.replace({ path: "/today", query: { step: "1", live: String(meeting.id) } });
    return;
  }
  void router.replace({ path: "/today", query: { step: "3", meeting: String(meeting.id) } });
}

function closeLive() {
  void router.replace({ path: "/today", query: { step: "1" } });
  void load();
}

function openDetail(id: number) {
  void router.replace({ path: "/today", query: { step: "3", meeting: String(id) } });
}

function closeDetail() {
  void router.replace({ path: "/today", query: { step: "3" } });
}

function onLiveFinished(id: number) {
  void load();
  void router.replace({ path: "/today", query: { step: "3", meeting: String(id) } });
}

async function measure() {
  await nextTick();
  const header = headerEl.value;
  const active = header?.querySelector<HTMLElement>(".step-pill.is-active");
  if (!header || !active) return;
  glider.value = { x: active.offsetLeft, w: active.offsetWidth };
}

watch(current, () => {
  void measure();
});

watch(
  () => route.fullPath,
  () => {
    const next = stepFromRoute();
    if (next !== current.value) {
      direction.value = next > current.value ? 1 : -1;
      current.value = next;
    }
  },
);

onMounted(async () => {
  current.value = stepFromRoute();
  await load();
  await measure();
  window.addEventListener("resize", measure);
});

onBeforeUnmount(() => {
  window.removeEventListener("resize", measure);
});
</script>

<template>
  <div class="desk-shell">
    <header class="hub">
      <strong>今日办公</strong>
      <nav>
        <button
          v-for="step in steps"
          :key="step.id"
          type="button"
          :class="{ on: current === step.id }"
          @click="go(step.id)"
        >
          {{ step.label }}
        </button>
      </nav>
      <span>本机</span>
    </header>

    <main ref="frameEl" class="desk-frame">
    <section class="desk-widgets">
      <WeatherCard />
      <EnergyBottle />
      <SeedCard />
    </section>

    <section class="stepper bento-glow" aria-label="主要功能">
      <div ref="headerEl" class="stepper-head">
        <i
          class="stepper-glider"
          :style="{ transform: `translateX(${glider.x}px)`, width: `${glider.w}px` }"
        ></i>
        <button
          v-for="step in steps"
          :key="step.id"
          class="step-pill"
          :class="{ 'is-active': current === step.id, 'is-done': current > step.id }"
          type="button"
          @click="go(step.id)"
        >
          <b>{{ current > step.id ? "✓" : step.id }}</b>
          <span>{{ step.label }}</span>
        </button>
      </div>

      <div class="stepper-body">
        <p v-if="error" class="error">{{ error }}</p>

        <LivePane
          v-if="current === 1 && liveId"
          :meeting-id="liveId"
          @back="closeLive"
          @finished="onLiveFinished"
        />

        <div v-else-if="current === 1" class="step-pane" :class="direction > 0 ? 'from-right' : 'from-left'">
          <h1>会议</h1>
          <p class="hello-sub">写下标题，打开麦克风，这场会会记在本机。</p>
          <form class="field" @submit.prevent="createMeeting">
            <input v-model="meetingTitle" type="text" maxlength="200" placeholder="例如：周会" />
            <button class="btn" type="submit" :disabled="creating">开始记录</button>
          </form>
          <div class="list">
            <p v-if="!meetings.length" class="empty">还没有会议。</p>
            <button
              v-for="meeting in meetings"
              :key="meeting.id"
              class="item meeting-pick"
              type="button"
              @click="openMeeting(meeting)"
            >
              <span class="thumb" :class="{ live: meeting.status === 'recording' }"></span>
              <div>
                <div class="item-title">{{ meeting.title }}</div>
                <div class="item-sub">{{ formatDay(meeting.started_at || meeting.created_at) }}</div>
              </div>
              <span class="item-meta">{{ statusLabel(meeting.status) }}</span>
            </button>
          </div>
        </div>

        <div v-else-if="current === 2" class="step-pane" :class="direction > 0 ? 'from-right' : 'from-left'">
          <h1>待办清单</h1>
          <p class="hello-sub">把今天要推进的事放在这里。</p>
          <form class="field" @submit.prevent="addTodo">
            <input v-model="todoTitle" type="text" maxlength="200" placeholder="写下一件要做的事" />
            <button class="btn btn-sage" type="submit">加入待办</button>
          </form>
          <div class="step-filters">
            <button type="button" :class="{ on: filter === 'open' }" @click="filter = 'open'">未完成</button>
            <button type="button" :class="{ on: filter === 'done' }" @click="filter = 'done'">已完成</button>
            <button type="button" :class="{ on: filter === 'all' }" @click="filter = 'all'">全部</button>
          </div>
          <div class="list">
            <p v-if="!visibleTodos.length" class="empty">这一栏还是空的。</p>
            <article v-for="todo in visibleTodos" :key="todo.id" class="todo" :class="{ done: todo.done }">
              <button class="todo-check" type="button" @click="toggleTodo(todo)">{{ todo.done ? "✓" : "○" }}</button>
              <div>
                <div class="todo-title">{{ todo.title }}</div>
                <div class="todo-sub">{{ formatDay(todo.created_at) }}</div>
              </div>
              <button class="icon-btn" type="button" @click="removeTodo(todo.id)">删</button>
            </article>
          </div>
        </div>

        <DetailPane v-else-if="current === 3 && detailId" :meeting-id="detailId" @back="closeDetail" />

        <div v-else-if="current === 3" class="step-pane" :class="direction > 0 ? 'from-right' : 'from-left'">
          <h1>纪要总结</h1>
          <p class="hello-sub">回看已经结束的会议，先看摘要，再看完整句子。</p>
          <div class="minutes-layout">
            <div class="list">
              <p v-if="!finishedMeetings.length" class="empty">还没有结束的会议。</p>
              <button
                v-for="meeting in finishedMeetings"
                :key="meeting.id"
                class="item minutes-pick"
                :class="{ on: selectedMinutes === meeting.id }"
                type="button"
                @click="openMinutes(meeting.id)"
              >
                <span class="thumb"></span>
                <div>
                  <div class="item-title">{{ meeting.title }}</div>
                  <div class="item-sub">{{ formatDay(meeting.ended_at || meeting.created_at) }}</div>
                </div>
              </button>
            </div>
            <div v-if="selectedMinutes" class="minutes-detail">
              <h2>摘要</h2>
              <p>{{ minutesSummary }}</p>
              <button class="bento-link" type="button" @click="selectedMinutes && openDetail(selectedMinutes)">打开完整纪要</button>
              <div class="captions">
                <article v-for="item in transcripts" :key="item.id" class="caption">
                  <time>{{ item.start_ms != null ? `${(item.start_ms / 1000).toFixed(1)}s` : formatDay(item.created_at) }}</time>
                  {{ item.text }}
                </article>
              </div>
            </div>
          </div>
        </div>

        <div v-else class="step-pane" :class="direction > 0 ? 'from-right' : 'from-left'">
          <h1>我的</h1>
          <p class="hello-sub">数据只保存在这台电脑，不需要登录。</p>
          <div class="stats">
            <div class="stat">
              <strong>{{ meetings.length }}</strong>
              <span>场会议</span>
            </div>
            <div class="stat">
              <strong>{{ openTodos.length }}</strong>
              <span>件待办</span>
            </div>
            <div class="stat">
              <strong>{{ health?.funasr_reachable ? "就绪" : "未连" }}</strong>
              <span>转写服务</span>
            </div>
          </div>
          <form class="field" @submit.prevent="addHotword">
            <input v-model="word" type="text" maxlength="64" placeholder="添加热词，例如：FunASR" />
            <button class="btn btn-sage" type="submit">添加</button>
          </form>
          <p v-if="!hotwords.length" class="empty">还没有热词。</p>
          <div v-for="item in hotwords" :key="item.id" class="hotword-row">
            <div>
              <div class="item-title">{{ item.word }}</div>
              <div class="item-sub">权重 {{ item.weight }}</div>
            </div>
            <button class="icon-btn" type="button" @click="removeHotword(item.id)">删</button>
          </div>
        </div>
      </div>

      <div class="stepper-foot">
        <button class="btn btn-ghost" type="button" :disabled="current === 1" @click="go(current - 1)">上一项</button>
        <button class="btn" type="button" :disabled="current === 4" @click="go(current + 1)">下一项</button>
      </div>
    </section>
    </main>
  </div>
</template>
