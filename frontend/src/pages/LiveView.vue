<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { api } from "../api";
import { MicCapture } from "../audio";
import type { LiveEvent, Meeting, Transcript } from "../types";

const route = useRoute();
const router = useRouter();
const meetingId = Number(route.params.id);

const meeting = ref<Meeting | null>(null);
const finals = ref<Transcript[]>([]);
const draft = ref("");
const error = ref("");
const capturing = ref(false);
const elapsed = ref(0);

let socket: WebSocket | null = null;
let mic: MicCapture | null = null;
let timer: number | null = null;
let startedAt = 0;

function captureErrorMessage(err: unknown): string {
  if (err instanceof DOMException) {
    if (err.name === "NotFoundError") return "没有找到麦克风。请确认电脑已接入麦克风，并允许浏览器使用。";
    if (err.name === "NotAllowedError") return "浏览器没有获得麦克风权限。请在地址栏允许麦克风后再试。";
    if (err.name === "NotReadableError") return "麦克风正被其他软件占用，请关闭后再试。";
  }
  return err instanceof Error ? err.message : "无法开始采集";
}

const elapsedLabel = computed(() => {
  const minutes = String(Math.floor(elapsed.value / 60)).padStart(2, "0");
  const seconds = String(elapsed.value % 60).padStart(2, "0");
  return `${minutes}:${seconds}`;
});

function tick() {
  elapsed.value = Math.floor((Date.now() - startedAt) / 1000);
}

async function load() {
  meeting.value = await api.getMeeting(meetingId);
  finals.value = await api.listTranscripts(meetingId);
}

function connectSocket() {
  const protocol = location.protocol === "https:" ? "wss" : "ws";
  socket = new WebSocket(`${protocol}://${location.host}/ws/meetings/${meetingId}`);
  socket.binaryType = "arraybuffer";
  socket.onmessage = (event) => {
    const payload = JSON.parse(event.data) as LiveEvent;
    if (payload.type === "partial") {
      draft.value = payload.text || "";
    }
    if (payload.type === "final" && payload.text) {
      draft.value = "";
      finals.value.push({
        id: payload.id || Date.now(),
        meeting_id: meetingId,
        text: payload.text,
        start_ms: payload.start_ms ?? null,
        end_ms: payload.end_ms ?? null,
        speaker_id: null,
        speaker_name: null,
        source: "funasr",
        created_at: new Date().toISOString(),
      });
    }
    if (payload.type === "error") {
      error.value = payload.message || "实时转写出错";
    }
  };
  socket.onerror = () => {
    error.value = "实时通道连接失败";
  };
}

async function startCapture() {
  error.value = "";
  try {
    await api.startMeeting(meetingId);
    connectSocket();
    await new Promise<void>((resolve, reject) => {
      if (!socket) return reject(new Error("实时通道未建立"));
      socket.addEventListener("open", () => resolve(), { once: true });
      socket.addEventListener("error", () => reject(new Error("实时通道连接失败")), { once: true });
    });
    mic = new MicCapture();
    await mic.start((chunk) => {
      if (socket?.readyState === WebSocket.OPEN) socket.send(chunk);
    });
    capturing.value = true;
    startedAt = Date.now();
    timer = window.setInterval(tick, 500);
  } catch (err) {
    error.value = captureErrorMessage(err);
    stopCapture(false);
  }
}

function stopCapture(sendStop: boolean) {
  mic?.stop();
  mic = null;
  if (sendStop && socket?.readyState === WebSocket.OPEN) {
    socket.send(JSON.stringify({ type: "stop" }));
  }
  socket?.close();
  socket = null;
  capturing.value = false;
  if (timer) window.clearInterval(timer);
  timer = null;
}

async function finishMeeting() {
  stopCapture(true);
  await api.stopMeeting(meetingId);
  await router.push(`/meetings/${meetingId}`);
}

onMounted(async () => {
  try {
    await load();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "会议不存在";
  }
});

onBeforeUnmount(() => stopCapture(true));
</script>

<template>
  <main class="page session">
    <p class="hello-sub">{{ capturing ? "正在听这场会" : "准备好后开始采集" }}</p>
    <h1>{{ meeting?.title || "实时会议" }}</h1>
    <p class="hello-sub">先用麦克风。确认后的句子会写入本机，草稿只显示在这一页。</p>
    <div class="timer">{{ elapsedLabel }}</div>
    <p class="hello-sub">
      <span v-if="capturing" class="pulse"></span>
      {{ capturing ? "采集中" : "未采集" }} · {{ finals.length }} 句
    </p>
    <div class="session-actions">
      <button class="btn btn-light" :disabled="capturing" @click="startCapture">开始采集</button>
      <button class="btn btn-ghost" style="color: var(--cream); box-shadow: inset 0 0 0 1px rgba(243,238,227,.24)" :disabled="!capturing" @click="stopCapture(true)">
        停止采集
      </button>
      <button class="btn btn-sage" @click="finishMeeting">结束会议</button>
    </div>
    <p v-if="error" class="error">{{ error }}</p>

    <div class="captions">
      <p v-if="!finals.length && !draft" class="empty">开始采集后，这里会出现实时字幕。</p>
      <article v-for="item in finals" :key="item.id" class="caption">
        <time>{{ item.start_ms != null ? `${(item.start_ms / 1000).toFixed(1)}s` : "已确认" }}</time>
        {{ item.text }}
      </article>
      <article v-if="draft" class="caption draft">
        <time>正在识别</time>
        {{ draft }}
      </article>
    </div>
  </main>
</template>
