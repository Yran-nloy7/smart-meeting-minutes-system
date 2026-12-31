<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { api, formatDay, greetingNow, statusLabel } from "../api";
import type { Health, Meeting, Todo } from "../types";

const router = useRouter();
const title = ref("");
const todoTitle = ref("");
const meetings = ref<Meeting[]>([]);
const todos = ref<Todo[]>([]);
const health = ref<Health | null>(null);
const error = ref("");
const creating = ref(false);

const openTodos = computed(() => todos.value.filter((item) => !item.done).slice(0, 4));
const recentMeetings = computed(() => meetings.value.slice(0, 4));
const greeting = greetingNow();

async function load() {
  error.value = "";
  try {
    const [meetingList, todoList, healthInfo] = await Promise.all([
      api.listMeetings(),
      api.listTodos(),
      api.health(),
    ]);
    meetings.value = meetingList;
    todos.value = todoList;
    health.value = healthInfo;
  } catch (err) {
    error.value = err instanceof Error ? err.message : "无法读取本机数据";
  }
}

async function createMeeting() {
  const nextTitle = title.value.trim();
  if (!nextTitle) {
    error.value = "先写一个会议标题";
    return;
  }
  creating.value = true;
  error.value = "";
  try {
    const meeting = await api.createMeeting(nextTitle);
    await api.startMeeting(meeting.id);
    await router.push(`/meetings/${meeting.id}/live`);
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

onMounted(load);
</script>

<template>
  <main class="page">
    <h1 class="hello">{{ greeting }}，今天从这里开始</h1>
    <p class="hello-sub">
      {{ openTodos.length ? `还有 ${openTodos.length} 件待办。` : "待办已经清空。" }}
      会议转写{{ health?.funasr_reachable ? "已经就绪" : "还没连上，可先记待办" }}。
    </p>

    <div class="chips">
      <button class="chip" type="button" @click="router.push('/todos')">
        <i>待</i>
        <span>待办</span>
      </button>
      <button class="chip" type="button" @click="router.push('/meetings')">
        <i>会</i>
        <span>开会</span>
      </button>
      <button class="chip" type="button" @click="router.push('/meetings')">
        <i>记</i>
        <span>纪要</span>
      </button>
      <button class="chip" type="button" @click="router.push('/settings')">
        <i>我</i>
        <span>本机</span>
      </button>
    </div>

    <section class="cream hero">
      <div>
        <h2>开始一场会议</h2>
        <p>用麦克风记下这场会。字幕确认后会保存在本机。</p>
        <form class="field" @submit.prevent="createMeeting">
          <input v-model="title" type="text" maxlength="200" placeholder="例如：开题讨论" />
          <button class="btn" type="submit" :disabled="creating">开始记录</button>
        </form>
      </div>
      <div class="hero-art" aria-hidden="true"></div>
    </section>

    <p v-if="error" class="error">{{ error }}</p>

    <section class="section">
      <div class="section-head">
        <h2 class="section-title">今日待办</h2>
        <RouterLink to="/todos">全部</RouterLink>
      </div>
      <form class="field" @submit.prevent="addTodo">
        <input v-model="todoTitle" type="text" maxlength="200" placeholder="写下一件要做的事" />
        <button class="btn btn-sage" type="submit">加入待办</button>
      </form>
      <div class="list" style="margin-top: 12px">
        <p v-if="!openTodos.length" class="empty">现在没有未完成的待办。</p>
        <article v-for="todo in openTodos" :key="todo.id" class="todo">
          <button class="todo-check" type="button" @click="toggleTodo(todo)">○</button>
          <div>
            <div class="todo-title">{{ todo.title }}</div>
            <div class="todo-sub">{{ formatDay(todo.created_at) }}</div>
          </div>
        </article>
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <h2 class="section-title">最近会议</h2>
        <RouterLink to="/meetings">全部</RouterLink>
      </div>
      <div class="list">
        <p v-if="!recentMeetings.length" class="empty">还没有会议。写个标题，就可以开始第一场。</p>
        <RouterLink
          v-for="meeting in recentMeetings"
          :key="meeting.id"
          class="item"
          :to="meeting.status === 'recording' ? `/meetings/${meeting.id}/live` : `/meetings/${meeting.id}`"
        >
          <span class="thumb" :class="{ live: meeting.status === 'recording' }"></span>
          <div>
            <div class="item-title">{{ meeting.title }}</div>
            <div class="item-sub">{{ formatDay(meeting.created_at) }}</div>
          </div>
          <span class="item-meta">{{ statusLabel(meeting.status) }}</span>
        </RouterLink>
      </div>
    </section>
  </main>
</template>
