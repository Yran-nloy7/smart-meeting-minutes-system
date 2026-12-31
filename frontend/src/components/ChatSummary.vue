<script setup lang="ts">
import { computed, ref } from "vue";
import { api } from "../api";
import type { Transcript } from "../types";
import WakeSlider from "./WakeSlider.vue";

const props = defineProps<{
  meetingId: number;
  title: string;
  hasAudio: boolean;
  items: Transcript[];
}>();

const emit = defineEmits<{
  back: [];
  updated: [];
}>();

const editingId = ref<number | null>(null);
const draftText = ref("");
const draftSpeaker = ref("");
const error = ref("");

const summary = computed(() => {
  const text = props.items.map((item) => item.text).join("");
  if (!text) return "这场会还没有可总结的句子。";
  return text.length > 120 ? `${text.slice(0, 120)}…` : text;
});

function speakerOf(item: Transcript, index: number) {
  return item.speaker_name || (index % 2 === 0 ? "发言人" : "记录");
}

function startEdit(item: Transcript, index: number) {
  editingId.value = item.id;
  draftText.value = item.text;
  draftSpeaker.value = speakerOf(item, index);
}

async function saveEdit() {
  if (!editingId.value) return;
  const text = draftText.value.trim();
  if (!text) return;
  try {
    await api.updateTranscript(props.meetingId, editingId.value, {
      text,
      speaker_name: draftSpeaker.value.trim(),
    });
    editingId.value = null;
    emit("updated");
  } catch (err) {
    error.value = err instanceof Error ? err.message : "保存失败";
  }
}
</script>

<template>
  <section class="chat-summary">
    <button class="text-link" type="button" @click="emit('back')">返回列表</button>
    <p class="chat-lead">{{ summary }}</p>
    <WakeSlider v-if="hasAudio" :src="api.audioUrl(meetingId)" />
    <p v-else class="quiet">这场会没有留下录音。</p>
    <p v-if="error" class="error">{{ error }}</p>
    <div class="chat-thread">
      <p v-if="!items.length" class="quiet">还没有确认下来的句子。</p>
      <article
        v-for="(item, index) in items"
        :key="item.id"
        class="chat-bubble"
        :class="{ mine: index % 2 === 1 }"
        @dblclick="startEdit(item, index)"
      >
        <header>
          <strong>{{ speakerOf(item, index) }}</strong>
          <time>{{ item.start_ms != null ? `${(item.start_ms / 1000).toFixed(1)}s` : "" }}</time>
        </header>
        <form v-if="editingId === item.id" class="chat-edit" @submit.prevent="saveEdit">
          <input v-model="draftSpeaker" type="text" maxlength="64" />
          <textarea v-model="draftText" rows="3"></textarea>
          <button class="text-link" type="submit">保存</button>
        </form>
        <p v-else>{{ item.text }}</p>
      </article>
    </div>
  </section>
</template>
