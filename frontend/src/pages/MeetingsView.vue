<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { api, formatDay, statusLabel } from "../api";
import type { Meeting } from "../types";

const router = useRouter();
const title = ref("");
const meetings = ref<Meeting[]>([]);
const error = ref("");
const creating = ref(false);

async function load() {
  error.value = "";
  try {
    meetings.value = await api.listMeetings();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "无法读取会议";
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

onMounted(load);
</script>

<template>
  <main class="page">
    <h1 class="hello">会议纪要</h1>
    <p class="hello-sub">开会时打开麦克风，结束后回看这场会的转写。</p>

    <section class="cream hero">
      <div>
        <h2>新开一场</h2>
        <p>标题写清楚，后面回看会更快找到。</p>
        <form class="field" @submit.prevent="createMeeting">
          <input v-model="title" type="text" maxlength="200" placeholder="例如：周会" />
          <button class="btn" type="submit" :disabled="creating">开始记录</button>
        </form>
      </div>
      <div class="hero-art" aria-hidden="true"></div>
    </section>

    <p v-if="error" class="error">{{ error }}</p>

    <section class="section">
      <div class="section-head">
        <h2 class="section-title">历史会议</h2>
        <span>{{ meetings.length }} 场</span>
      </div>
      <div class="list">
        <p v-if="!meetings.length" class="empty">还没有会议记录。</p>
        <RouterLink
          v-for="meeting in meetings"
          :key="meeting.id"
          class="item"
          :to="meeting.status === 'recording' ? `/meetings/${meeting.id}/live` : `/meetings/${meeting.id}`"
        >
          <span class="thumb" :class="{ live: meeting.status === 'recording' }"></span>
          <div>
            <div class="item-title">{{ meeting.title }}</div>
            <div class="item-sub">{{ formatDay(meeting.started_at || meeting.created_at) }}</div>
          </div>
          <span class="item-meta">{{ statusLabel(meeting.status) }}</span>
        </RouterLink>
      </div>
    </section>
  </main>
</template>
