<script setup lang="ts">
import { onMounted, ref, watch } from "vue";
import { api } from "../api";
import type { Meeting, Transcript } from "../types";
import ChatSummary from "./ChatSummary.vue";

const props = defineProps<{ meetingId: number }>();
const emit = defineEmits<{ back: [] }>();

const meeting = ref<Meeting | null>(null);
const transcripts = ref<Transcript[]>([]);
const error = ref("");

async function load() {
  meeting.value = await api.getMeeting(props.meetingId);
  transcripts.value = await api.listTranscripts(props.meetingId);
}

watch(
  () => props.meetingId,
  async () => {
    try {
      await load();
    } catch (err) {
      error.value = err instanceof Error ? err.message : "无法读取会议详情";
    }
  },
);

onMounted(async () => {
  try {
    await load();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "无法读取会议详情";
  }
});
</script>

<template>
  <div>
    <p v-if="error" class="error">{{ error }}</p>
    <ChatSummary
      v-if="meeting"
      :meeting-id="meeting.id"
      :title="meeting.title"
      :has-audio="meeting.has_audio"
      :items="transcripts"
      @back="emit('back')"
      @updated="load"
    />
  </div>
</template>
