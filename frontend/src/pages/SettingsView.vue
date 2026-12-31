<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { api } from "../api";
import type { Health, Hotword, Meeting, Todo } from "../types";

const health = ref<Health | null>(null);
const hotwords = ref<Hotword[]>([]);
const meetings = ref<Meeting[]>([]);
const todos = ref<Todo[]>([]);
const word = ref("");
const error = ref("");

const openCount = computed(() => todos.value.filter((item) => !item.done).length);

async function load() {
  error.value = "";
  try {
    const [healthInfo, hotwordList, meetingList, todoList] = await Promise.all([
      api.health(),
      api.listHotwords(),
      api.listMeetings(),
      api.listTodos(),
    ]);
    health.value = healthInfo;
    hotwords.value = hotwordList;
    meetings.value = meetingList;
    todos.value = todoList;
  } catch (err) {
    error.value = err instanceof Error ? err.message : "无法读取本机设置";
  }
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

onMounted(load);
</script>

<template>
  <main class="page profile">
    <div class="avatar">我</div>
    <h1 class="hello" style="margin-top: 16px">本机助手</h1>
    <p class="hello-sub">数据只保存在这台电脑，不需要登录。</p>

    <div class="stats">
      <div class="stat">
        <strong>{{ meetings.length }}</strong>
        <span>场会议</span>
      </div>
      <div class="stat">
        <strong>{{ openCount }}</strong>
        <span>件待办</span>
      </div>
      <div class="stat">
        <strong>{{ health?.funasr_reachable ? "就绪" : "未连" }}</strong>
        <span>转写服务</span>
      </div>
    </div>

    <section class="settings-block">
      <div class="section-head">
        <h2 class="section-title">服务状态</h2>
        <span>{{ health?.status === "ok" ? "后端正常" : "后端未连接" }}</span>
      </div>
      <div class="item">
        <div>
          <div class="item-title">识别引擎</div>
          <div class="item-sub">{{ health?.asr_engine || "未知" }}</div>
        </div>
        <span class="item-meta">FunASR {{ health?.funasr_reachable ? "可达" : "未连接" }}</span>
      </div>
      <div class="item" style="margin-top: 10px">
        <div>
          <div class="item-title">说话人分离</div>
          <div class="item-sub">当前保持关闭</div>
        </div>
        <span class="item-meta">{{ health?.speaker_engine || "disabled" }}</span>
      </div>
    </section>

    <section class="settings-block">
      <div class="section-head">
        <h2 class="section-title">热词</h2>
        <span>开会时提高人名和术语识别率</span>
      </div>
      <form class="field" @submit.prevent="addHotword">
        <input v-model="word" type="text" maxlength="64" placeholder="例如：FunASR" />
        <button class="btn btn-sage" type="submit">添加热词</button>
      </form>
      <p v-if="error" class="error">{{ error }}</p>
      <p v-if="!hotwords.length" class="empty">还没有热词。</p>
      <div v-for="item in hotwords" :key="item.id" class="hotword-row">
        <div>
          <div class="item-title">{{ item.word }}</div>
          <div class="item-sub">权重 {{ item.weight }}</div>
        </div>
        <button class="icon-btn" type="button" @click="removeHotword(item.id)">删</button>
      </div>
    </section>
  </main>
</template>
