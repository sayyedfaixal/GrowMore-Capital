import { http, stream, type StreamCallbacks } from "./http"

export interface MeResponse {
  id: string
  email: string | null
}

export interface Thread {
  id: string
  user_id: string
  title: string | null
  created_at: string
  updated_at: string
}

export interface ChatMessage {
  id: string
  thread_id: string
  role: "user" | "assistant"
  sequence: number
  content: string
  created_at: string
}

export interface StreamMessage {
  role: string
  content: string
}

export const api = {
  me: () => http.get<MeResponse>("/auth/me"),

  listThreads: () => http.get<Thread[]>("/chat/threads"),

  createThread: (title?: string) =>
    http.post<Thread>("/chat/threads", { title }),

  getThread: (threadId: string) =>
    http.get<Thread>(`/chat/threads/${threadId}`),

  listMessages: (threadId: string) =>
    http.get<ChatMessage[]>(`/chat/threads/${threadId}/messages`),

  streamChat: (
    threadId: string,
    messages: StreamMessage[],
    callbacks: StreamCallbacks,
    signal?: AbortSignal
  ) =>
    stream(
      "/chat/stream",
      { thread_id: threadId, messages },
      callbacks,
      signal
    ),
}
