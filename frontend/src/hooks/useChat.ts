import { useCallback, useEffect, useRef, useState } from "react"

import { api, type ChatMessage, type StreamMessage, type Thread } from "@/lib/api"

type ChatStatus = "idle" | "loading" | "streaming" | "error"

interface UseChatOptions {
  threadId?: string
  onThreadCreated?: (thread: Thread) => void
}

interface UseChatReturn {
  messages: ChatMessage[]
  input: string
  setInput: (value: string) => void
  status: ChatStatus
  error: Error | null
  submit: (overrideContent?: string) => Promise<void>
}

const STREAMING_MESSAGE_ID = "assistant-streaming"

function toStreamMessage(message: ChatMessage): StreamMessage {
  return {
    role: message.role,
    content: message.content,
  }
}

export function useChat(options: UseChatOptions = {}): UseChatReturn {
  const { threadId, onThreadCreated } = options
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState("")
  const [status, setStatus] = useState<ChatStatus>("idle")
  const [error, setError] = useState<Error | null>(null)
  const abortControllerRef = useRef<AbortController | null>(null)

  useEffect(() => {
    if (!threadId) {
      setMessages([])
      setStatus("idle")
      setError(null)
      return
    }

    setStatus("loading")
    setError(null)

    api
      .listMessages(threadId)
      .then((loaded) => {
        setMessages(loaded)
        setStatus("idle")
      })
      .catch((err) => {
        setError(err instanceof Error ? err : new Error(String(err)))
        setStatus("error")
      })

    return () => {
      abortControllerRef.current?.abort()
    }
  }, [threadId])

  const submit = useCallback(
    async (overrideContent?: string) => {
      const content = (overrideContent ?? input).trim()
      if (!content || status !== "idle") return

      setInput("")
      setError(null)

      let targetThreadId = threadId
      let createdThread: Thread | undefined

      if (!targetThreadId) {
        try {
          createdThread = await api.createThread(content.slice(0, 100))
          targetThreadId = createdThread.id
        } catch (err) {
          setError(err instanceof Error ? err : new Error(String(err)))
          setStatus("error")
          return
        }
      }

      const userMessage: ChatMessage = {
        id: `temp-user-${Date.now()}`,
        thread_id: targetThreadId,
        role: "user",
        sequence: messages.length,
        content,
        created_at: new Date().toISOString(),
      }

      const conversation: StreamMessage[] = [
        ...messages.map(toStreamMessage),
        { role: "user", content },
      ]

      setMessages((prev) => [...prev, userMessage])
      setStatus("streaming")

      const abortController = new AbortController()
      abortControllerRef.current = abortController

      try {
        await api.streamChat(
          targetThreadId,
          conversation,
          {
            onText: (text) => {
              setMessages((prev) => {
                const others = prev.filter((m) => m.id !== STREAMING_MESSAGE_ID)
                const existing = prev.find((m) => m.id === STREAMING_MESSAGE_ID)
                return [
                  ...others,
                  {
                    id: STREAMING_MESSAGE_ID,
                    thread_id: targetThreadId,
                    role: "assistant",
                    sequence: userMessage.sequence + 1,
                    content: (existing?.content ?? "") + text,
                    created_at: new Date().toISOString(),
                  },
                ]
              })
            },
            onFinish: () => {
              setStatus("idle")
            },
            onError: (err) => {
              throw err
            },
          },
          abortController.signal
        )

        if (createdThread && onThreadCreated) {
          onThreadCreated(createdThread)
        }
      } catch (err) {
        if (err instanceof Error && err.name === "AbortError") {
          setStatus("idle")
        } else {
          setError(err instanceof Error ? err : new Error(String(err)))
          setStatus("error")
        }
      } finally {
        abortControllerRef.current = null
      }
    },
    [input, status, threadId, messages, onThreadCreated]
  )

  return {
    messages,
    input,
    setInput,
    status,
    error,
    submit,
  }
}
