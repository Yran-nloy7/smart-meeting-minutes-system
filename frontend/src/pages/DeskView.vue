<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import AmbientBg from "../components/AmbientBg.vue";
import CardNav from "../components/CardNav.vue";
import ChatSummary from "../components/ChatSummary.vue";
import DetailPane from "../components/DetailPane.vue";
import LivePane from "../components/LivePane.vue";
import PomodoroCard from "../components/PomodoroCard.vue";
import SeedCard from "../components/SeedCard.vue";
import SleepCard from "../components/SleepCard.vue";
import SloshBottle from "../components/SloshBottle.vue";
import SpringCheck from "../components/SpringCheck.vue";
import SwipeRow from "../components/SwipeRow.vue";
import WeatherCard from "../components/WeatherCard.vue";
import { api, defaultDueLocal, formatDay, isOverdue, toIso } from "../api";
import type { Health, Hotword, Meeting, Todo, Transcript } from "../types";

const route = useRoute();
const router = useRouter();
const current = ref(1);
const meetings = ref<Meeting[]>([]);
const todos = ref<Todo[]>([]);
const health = ref<Health | null>(null);
const hotwords = ref<Hotword[]>([]);
const transcripts = ref<Transcript[]>([]);
const selectedMinutes = ref<number | null>(null);
const meetingTitle = ref("");
const naming = ref(false);
const todoTitle = ref("");
const todoDue = ref(defaultDueLocal());
const word = ref("");
const filter = ref<"open" | "done" | "all">("open");
const error = ref("");
const creating = ref(false);
const reorderMode = ref(false);
const renameId = ref<number | null>(null);
const renameDraft = ref("");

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
const pendingMeetings = computed(() => meetings.value.filter((item) => item.status !== "stopped"));
const finishedMeetings = computed(() => meetings.value.filter((item) => item.status === "stopped"));
const selectedMeeting = computed(() => finishedMeetings.value.find((item) => item.id === selectedMinutes.value) || null);

function stepFromRoute() {
  if (route.query.live) return 1;
  if (route.query.meeting) return 3;
  const raw = Number(route.query.step);
  if (raw >= 1 && raw <= 5) return raw;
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
  } catch (err) {
    error.value = err instanceof Error ? err.message : "无法读取本机数据";
  }
}

async function openMinutes(id: number) {
  selectedMinutes.value = id;
  transcripts.value = await api.listTranscripts(id);
}

function beginRecord() {
  naming.value = true;
  meetingTitle.value = "";
}

async function createMeeting() {
  const nextTitle = meetingTitle.value.trim();
  if (!nextTitle) {
    error.value = "先给这场会起个名字";
    return;
  }
  creating.value = true;
  error.value = "";
  try {
    const meeting = await api.createMeeting(nextTitle);
    await api.startMeeting(meeting.id);
    meetingTitle.value = "";
    naming.value = false;
    await load();
    await router.replace({ path: "/today", query: { step: "1", live: String(meeting.id) } });
  } catch (err) {
    error.value = err instanceof Error ? err.message : "创建会议失败";
  } finally {
    creating.value = false;
  }
}

async function resumeMeeting(meeting: Meeting) {
  if (meeting.status === "created") await api.startMeeting(meeting.id);
  await router.replace({ path: "/today", query: { step: "1", live: String(meeting.id) } });
}

async function addTodo() {
  const next = todoTitle.value.trim();
  if (!next) return;
  try {
    await api.createTodo(next, undefined, toIso(todoDue.value));
    todoTitle.value = "";
    todoDue.value = defaultDueLocal();
    await load();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "待办添加失败";
  }
}

async function toggleTodo(todo: Todo) {
  await api.updateTodo(todo.id, { done: !todo.done });
  await load();
}

async function postponeTodo(todo: Todo) {
  const base = todo.due_at ? new Date(todo.due_at) : new Date();
  base.setDate(base.getDate() + 1);
  await api.updateTodo(todo.id, { due_at: base.toISOString() });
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
  current.value = Math.min(5, Math.max(1, step));
  selectedMinutes.value = null;
  naming.value = false;
  reorderMode.value = false;
  void router.replace({ path: "/today", query: { step: String(current.value) } });
}

function closeLive() {
  void router.replace({ path: "/today", query: { step: "1" } });
  void load();
}

function closeDetail() {
  selectedMinutes.value = null;
  void router.replace({ path: "/today", query: { step: "3" } });
}

function onLiveFinished(id: number) {
  void load();
  void router.replace({ path: "/today", query: { step: "3", meeting: String(id) } });
}

async function pinMeeting(meeting: Meeting) {
  await api.updateMeeting(meeting.id, { pinned: !meeting.pinned });
  await load();
}

function startRename(meeting: Meeting) {
  renameId.value = meeting.id;
  renameDraft.value = meeting.title;
}

async function saveRename() {
  if (!renameId.value) return;
  const title = renameDraft.value.trim();
  if (!title) return;
  await api.updateMeeting(renameId.value, { title });
  renameId.value = null;
  await load();
}

async function removeMeeting(id: number) {
  await api.deleteMeeting(id);
  if (selectedMinutes.value === id) selectedMinutes.value = null;
  await load();
}

async function moveMeeting(id: number, direction: number) {
  const list = [...finishedMeetings.value];
  const index = list.findIndex((item) => item.id === id);
  const next = index + direction;
  if (index < 0 || next < 0 || next >= list.length) return;
  const swap = list[next];
  await api.updateMeeting(id, { sort_order: swap.sort_order });
  await api.updateMeeting(swap.id, { sort_order: list[index].sort_order || index });
  await load();
}

watch(
  () => route.fullPath,
  () => {
    current.value = stepFromRoute();
  },
);

onMounted(async () => {
  current.value = stepFromRoute();
  await load();
  if (detailId.value) await openMinutes(detailId.value);
});
</script>

<template>
  <div class="desk-shell">
    <AmbientBg />
    <div class="phone-board">
      <CardNav :current="current" @select="go" />

      <main class="desk-pane">
        <header class="desk-head">
          <h1>today.</h1>
        </header>
        <p v-if="error" class="error">{{ error }}</p>

        <LivePane v-if="current === 1 && liveId" :meeting-id="liveId" @back="closeLive" @finished="onLiveFinished" />

        <div v-else-if="current === 1" class="meet-stage">
          <article class="hero-card">
            <p>开会时打开麦克风，字幕确认后会留在本机。</p>
            <div v-if="!naming" class="meet-idle">
              <button class="pill-btn" type="button" @click="beginRecord">开始记录</button>
            </div>
            <form v-else class="meet-name" @submit.prevent="createMeeting">
              <input v-model="meetingTitle" type="text" maxlength="200" placeholder="给这场会起个名字" autofocus />
              <button class="pill-btn" type="submit" :disabled="creating">开始</button>
              <button class="text-link" type="button" @click="naming = false">取消</button>
            </form>
          </article>
          <button
            v-for="meeting in pendingMeetings"
            :key="meeting.id"
            class="list-row"
            type="button"
            @click="resumeMeeting(meeting)"
          >
            <span>
              <strong>{{ meeting.title }}</strong>
              <em>{{ meeting.status === "recording" ? "这场会还在进行" : "已建好，点这里开始" }}</em>
            </span>
            <b>›</b>
          </button>
          <p v-if="!pendingMeetings.length" class="quiet">现在没有进行中的会议。</p>
        </div>

        <div v-else-if="current === 2" class="todo-stage">
          <form class="todo-compose" @submit.prevent="addTodo">
            <input v-model="todoTitle" type="text" maxlength="200" placeholder="写下一件要做的事" />
            <input v-model="todoDue" type="datetime-local" />
            <button class="pill-btn" type="submit">加入</button>
          </form>
          <div class="step-filters">
            <button type="button" :class="{ on: filter === 'open' }" @click="filter = 'open'">未完成</button>
            <button type="button" :class="{ on: filter === 'done' }" @click="filter = 'done'">已完成</button>
            <button type="button" :class="{ on: filter === 'all' }" @click="filter = 'all'">全部</button>
          </div>
          <p v-if="!visibleTodos.length" class="quiet">这一栏还是空的。</p>
          <article v-for="todo in visibleTodos" :key="todo.id" class="todo-line" :class="{ done: todo.done, late: isOverdue(todo) }">
            <SpringCheck :checked="todo.done" @toggle="toggleTodo(todo)" />
            <div>
              <div class="todo-title" :class="{ struck: todo.done }">{{ todo.title }}</div>
              <div class="todo-sub">
                {{ todo.due_at ? `截止 ${formatDay(todo.due_at)}` : "未设时限" }}
                <em v-if="isOverdue(todo)">已超时</em>
              </div>
              <div v-if="isOverdue(todo)" class="todo-late-actions">
                <button class="text-link" type="button" @click="postponeTodo(todo)">延期一天</button>
                <button class="text-link" type="button" @click="toggleTodo(todo)">标为完成</button>
              </div>
            </div>
            <button class="text-link" type="button" @click="removeTodo(todo.id)">删除</button>
          </article>
        </div>

        <DetailPane v-else-if="current === 3 && detailId" :meeting-id="detailId" @back="closeDetail" />

        <ChatSummary
          v-else-if="current === 3 && selectedMeeting"
          :meeting-id="selectedMeeting.id"
          :title="selectedMeeting.title"
          :has-audio="selectedMeeting.has_audio"
          :items="transcripts"
          @back="selectedMinutes = null"
          @updated="openMinutes(selectedMeeting.id)"
        />

        <div v-else-if="current === 3" class="minutes-stage">
          <p v-if="reorderMode" class="quiet">
            长按已开启排序，用上下调整顺序。
            <button class="text-link" type="button" @click="reorderMode = false">完成</button>
          </p>
          <p v-if="!finishedMeetings.length" class="quiet">还没有结束的会议。</p>
          <SwipeRow
            v-for="meeting in finishedMeetings"
            :key="meeting.id"
            :pinned="meeting.pinned"
            @open="reorderMode ? undefined : openMinutes(meeting.id)"
            @pin="pinMeeting(meeting)"
            @rename="startRename(meeting)"
            @remove="removeMeeting(meeting.id)"
            @reorder="reorderMode = true"
          >
            <div class="minute-line">
              <strong>{{ meeting.title }}</strong>
              <span>{{ formatDay(meeting.ended_at || meeting.created_at) }}{{ meeting.pinned ? " · 置顶" : "" }}</span>
              <div v-if="reorderMode" class="reorder-actions">
                <button class="text-link" type="button" @click.stop="moveMeeting(meeting.id, -1)">上移</button>
                <button class="text-link" type="button" @click.stop="moveMeeting(meeting.id, 1)">下移</button>
              </div>
            </div>
          </SwipeRow>
          <form v-if="renameId" class="meet-name" @submit.prevent="saveRename">
            <input v-model="renameDraft" type="text" maxlength="200" />
            <button class="text-link" type="submit">保存</button>
          </form>
        </div>

        <div v-else-if="current === 4" class="mine-stage">
          <article class="hero-card">
            <p>数据只保存在这台电脑，不需要登录。</p>
            <div class="mine-stats">
              <div>
                <strong>{{ meetings.length }}</strong>
                <span>场会议</span>
              </div>
              <div>
                <strong>{{ openTodos.length }}</strong>
                <span>件待办</span>
              </div>
              <div>
                <strong>{{ health?.funasr_reachable ? "就绪" : "未连" }}</strong>
                <span>转写服务</span>
              </div>
            </div>
          </article>
          <form class="todo-compose" @submit.prevent="addHotword">
            <input v-model="word" type="text" maxlength="64" placeholder="添加热词，例如：FunASR" />
            <button class="pill-btn" type="submit">添加</button>
          </form>
          <p v-if="!hotwords.length" class="quiet">还没有热词。</p>
          <div v-for="item in hotwords" :key="item.id" class="hotword-line">
            <span>{{ item.word }}</span>
            <button class="text-link" type="button" @click="removeHotword(item.id)">删除</button>
          </div>
        </div>

        <section v-else class="desk-widgets">
          <WeatherCard />
          <SloshBottle />
          <PomodoroCard />
          <SeedCard />
          <SleepCard />
        </section>
      </main>
    </div>
  </div>
</template>
