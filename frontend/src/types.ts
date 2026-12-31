export type Meeting = {
  id: number;
  title: string;
  status: string;
  created_at: string;
  started_at: string | null;
  ended_at: string | null;
  pinned: boolean;
  sort_order: number;
  has_audio: boolean;
};

export type Transcript = {
  id: number;
  meeting_id: number;
  text: string;
  start_ms: number | null;
  end_ms: number | null;
  speaker_id: string | null;
  speaker_name: string | null;
  source: string;
  created_at: string;
};

export type Hotword = {
  id: number;
  word: string;
  weight: number;
  created_at: string;
};

export type Todo = {
  id: number;
  title: string;
  done: boolean;
  meeting_id: number | null;
  due_at: string | null;
  created_at: string;
  updated_at: string;
};

export type Health = {
  status: string;
  asr_engine: string;
  speaker_engine: string;
  funasr_reachable: boolean;
};

export type LiveEvent = {
  type: "ready" | "partial" | "final" | "ended" | "error";
  text?: string;
  message?: string;
  id?: number;
  start_ms?: number | null;
  end_ms?: number | null;
};
