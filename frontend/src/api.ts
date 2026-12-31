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
  startMeeting: (id: number) => request<Meeting>(`/api/meetings/${id}/start`, { method: "POST" }),
  stopMeeting: (id: number) => request<Meeting>(`/api/meetings/${id}/stop`, { method: "POST" }),
  listTranscripts: (id: number) => request<Transcript[]>(`/api/meetings/${id}/transcripts`),
  listHotwords: () => request<Hotword[]>("/api/hotwords"),
  createHotword: (word: string) =>
    request<Hotword>("/api/hotwords", { method: "POST", body: JSON.stringify({ word, weight: 20 }) }),
  deleteHotword: (id: number) => request<{ ok: boolean }>(`/api/hotwords/${id}`, { method: "DELETE" }),
  listTodos: () => request<Todo[]>("/api/todos"),
  createTodo: (title: string, meetingId?: number) =>
    request<Todo>("/api/todos", {
      method: "POST",
      body: JSON.stringify({ title, meeting_id: meetingId ?? null }),
    }),
  updateTodo: (id: number, payload: { title?: string; done?: boolean }) =>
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
