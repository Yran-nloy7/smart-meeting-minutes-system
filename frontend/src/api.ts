import type { Health, Hotword, Meeting, Todo, Transcript } from "./types";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    ...init,
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `请求失败：${response.status}`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  health: () => request<Health>("/api/health"),
  listMeetings: () => request<Meeting[]>("/api/meetings"),
  createMeeting: (title: string) =>
    request<Meeting>("/api/meetings", { method: "POST", body: JSON.stringify({ title }) }),
  getMeeting: (id: number) => request<Meeting>(`/api/meetings/${id}`),
  updateMeeting: (id: number, payload: { title?: string; pinned?: boolean; sort_order?: number }) =>
    request<Meeting>(`/api/meetings/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteMeeting: (id: number) => request<{ ok: boolean }>(`/api/meetings/${id}`, { method: "DELETE" }),
  startMeeting: (id: number) => request<Meeting>(`/api/meetings/${id}/start`, { method: "POST" }),
  stopMeeting: (id: number) => request<Meeting>(`/api/meetings/${id}/stop`, { method: "POST" }),
  listTranscripts: (id: number) => request<Transcript[]>(`/api/meetings/${id}/transcripts`),
  updateTranscript: (meetingId: number, segmentId: number, payload: { text?: string; speaker_name?: string }) =>
    request<Transcript>(`/api/meetings/${meetingId}/transcripts/${segmentId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  audioUrl: (id: number) => `/api/meetings/${id}/audio`,
  listHotwords: () => request<Hotword[]>("/api/hotwords"),
  createHotword: (word: string) =>
    request<Hotword>("/api/hotwords", { method: "POST", body: JSON.stringify({ word, weight: 20 }) }),
  deleteHotword: (id: number) => request<{ ok: boolean }>(`/api/hotwords/${id}`, { method: "DELETE" }),
  listTodos: () => request<Todo[]>("/api/todos"),
  createTodo: (title: string, meetingId?: number, dueAt?: string | null) =>
    request<Todo>("/api/todos", {
      method: "POST",
      body: JSON.stringify({ title, meeting_id: meetingId ?? null, due_at: dueAt ?? null }),
    }),
  updateTodo: (id: number, payload: { title?: string; done?: boolean; due_at?: string | null }) =>
    request<Todo>(`/api/todos/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteTodo: (id: number) => request<{ ok: boolean }>(`/api/todos/${id}`, { method: "DELETE" }),
};

export function formatTime(value: string | null): string {
  if (!value) return "未开始";
  return new Date(value).toLocaleString("zh-CN", { hour12: false });
}

export function formatDay(value: string | null): string {
  if (!value) return "未开始";
  return new Date(value).toLocaleString("zh-CN", {
    month: "numeric",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

export function statusLabel(status: string): string {
  if (status === "recording") return "进行中";
  if (status === "stopped") return "已结束";
  return "未开始";
}

export function greetingNow(): string {
  const hour = new Date().getHours();
  if (hour < 11) return "早上好";
  if (hour < 14) return "中午好";
  if (hour < 18) return "下午好";
  return "晚上好";
}

export function defaultDueLocal(): string {
  const date = new Date();
  date.setHours(18, 0, 0, 0);
  if (date.getTime() < Date.now()) date.setDate(date.getDate() + 1);
  const pad = (value: number) => String(value).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

export function toIso(localValue: string): string | null {
  if (!localValue) return null;
  const date = new Date(localValue);
  return Number.isNaN(date.getTime()) ? null : date.toISOString();
}

export function isOverdue(todo: Todo): boolean {
  if (todo.done || !todo.due_at) return false;
  return new Date(todo.due_at).getTime() < Date.now();
}
