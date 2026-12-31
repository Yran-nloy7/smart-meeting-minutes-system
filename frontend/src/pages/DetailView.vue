<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useRoute } from "vue-router";
import { api, formatTime, statusLabel } from "../api";
import type { Meeting, Todo, Transcript } from "../types";

const route = useRoute();
const meetingId = Number(route.params.id);
const meeting = ref<Meeting | null>(null);
const transcripts = ref<Transcript[]>([]);
const todos = ref<Todo[]>([]);
const todoTitle = ref("");
const error = ref("");

async function load() {
  meeting.value = await api.getMeeting(meetingId);
  transcripts.value = await api.listTranscripts(meetingId);
  todos.value = (await api.listTodos()).filter((item) => item.meeting_id === meetingId);
}

async function addTodo() {
  const next = todoTitle.value.trim();
  if (!next) return;
  try {
    await api.createTodo(next, meetingId);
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

onMounted(async () => {
  try {
    await load();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "无法读取会议详情";
  }
});
</script>

<template>
  <main class="page">
    <p class="hello-sub">{{ meeting ? statusLabel(meeting.status) : "读取中" }}</p>
    <h1 class="hello">{{ meeting?.title || "会议详情" }}</h1>
    <p class="hello-sub">这场会的转写保存在本机。可以把会后要做的事直接记成待办。</p>

    <section class="cream">
      <h2>会后待办</h2>
      <p>从这场会里记下一件要跟进的事。</p>
      <form class="field" @submit.prevent="addTodo">
        <input v-model="todoTitle" type="text" maxlength="200" placeholder="例如：补一份实验数据" />
        <button class="btn" type="submit">加入待办</button>
      </form>
      <div class="list" style="margin-top: 14px">
        <article v-for="todo in todos" :key="todo.id" class="todo" :class="{ done: todo.done }" style="background: var(--cream-2); color: var(--ink)">
          <button class="todo-check" type="button" @click="toggleTodo(todo)">{{ todo.done ? "✓" : "○" }}</button>
          <div class="todo-title">{{ todo.title }}</div>
        </article>
      </div>
    </section>

    <p v-if="error" class="error">{{ error }}</p>

    <section class="section">
      <div class="section-head">
        <h2 class="section-title">完整转写</h2>
        <span>{{ transcripts.length }} 句 · {{ formatTime(meeting?.started_at || meeting?.created_at || null) }}</span>
      </div>
      <div class="captions" style="width: 100%; margin-top: 0">
        <p v-if="!transcripts.length" class="empty">这场会还没有确认下来的句子。</p>
        <article v-for="item in transcripts" :key="item.id" class="caption">
          <time>{{ item.start_ms != null ? `${(item.start_ms / 1000).toFixed(1)}s` : formatTime(item.created_at) }}</time>
          {{ item.text }}
        </article>
      </div>
    </section>
  </main>
</template>
