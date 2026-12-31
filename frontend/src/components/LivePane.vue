<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { api } from "../api";
import { MicCapture } from "../audio";
import type { LiveEvent, Meeting, Transcript } from "../types";
import VoicePill from "./VoicePill.vue";

const props = defineProps<{ meetingId: number }>();
const emit = defineEmits<{ finished: [id: number]; back: [] }>();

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

const elapsedLabel = computed(() => elapsed.value);

function tick() {
  elapsed.value = Math.floor((Date.now() - startedAt) / 1000);
}

async function load() {
  meeting.value = await api.getMeeting(props.meetingId);
  finals.value = await api.listTranscripts(props.meetingId);
}

function connectSocket() {
  const protocol = location.protocol === "https:" ? "wss" : "ws";
  socket = new WebSocket(`${protocol}://${location.host}/ws/meetings/${props.meetingId}`);
  socket.binaryType = "arraybuffer";
  socket.onmessage = (event) => {
    const payload = JSON.parse(event.data) as LiveEvent;
    if (payload.type === "partial") draft.value = payload.text || "";
    if (payload.type === "final" && payload.text) {
      draft.value = "";
      finals.value.push({
        id: payload.id || Date.now(),
        meeting_id: props.meetingId,
        text: payload.text,
        start_ms: payload.start_ms ?? null,
        end_ms: payload.end_ms ?? null,
        speaker_id: null,
        speaker_name: null,
        source: "funasr",
        created_at: new Date().toISOString(),
      });
    }
    if (payload.type === "error") error.value = payload.message || "实时转写出错";
  };
  socket.onerror = () => {
    error.value = "实时通道连接失败";
  };
}

async function startCapture() {
  error.value = "";
  try {
    await api.startMeeting(props.meetingId);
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
  await api.stopMeeting(props.meetingId);
  emit("finished", props.meetingId);
}

function onPill() {
  if (capturing.value) {
    void finishMeeting();
    return;
  }
  void startCapture();
}

watch(
  () => props.meetingId,
  async () => {
    stopCapture(true);
    try {
      await load();
      await startCapture();
    } catch (err) {
      error.value = err instanceof Error ? err.message : "会议不存在";
    }
  },
);

onMounted(async () => {
  try {
    await load();
    await startCapture();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "会议不存在";
  }
});

onBeforeUnmount(() => stopCapture(true));
</script>

<template>
  <div class="live-stage">
    <button class="text-link" type="button" @click="emit('back')">返回</button>
    <p class="live-title">{{ meeting?.title || "实时会议" }}</p>
    <VoicePill :active="capturing" :elapsed="elapsedLabel" @press="onPill" />
    <p class="quiet">{{ capturing ? "再点一次结束这场会" : "点胶囊重新开始听" }}</p>
    <p v-if="error" class="error">{{ error }}</p>
    <div class="chat-thread live-thread">
      <p v-if="!finals.length && !draft" class="quiet">开始后，句子会出现在这里。</p>
      <article v-for="(item, index) in finals" :key="item.id" class="chat-bubble" :class="{ mine: index % 2 === 1 }">
        <header>
          <strong>{{ item.speaker_name || "发言人" }}</strong>
        </header>
        <p>{{ item.text }}</p>
      </article>
      <article v-if="draft" class="chat-bubble draft">
        <header><strong>正在识别</strong></header>
        <p>{{ draft }}</p>
      </article>
    </div>
  </div>
</template>
