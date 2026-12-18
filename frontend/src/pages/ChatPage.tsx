import { useCallback, useEffect, useState } from "react"
import { useNavigate, useParams } from "react-router-dom"

import { ChatLayout } from "@/components/chat/ChatLayout"
import { EmptyChatState } from "@/components/chat/EmptyChatState"
import { MessageInput } from "@/components/chat/MessageInput"
import { MessageList } from "@/components/chat/MessageList"
import { useChat } from "@/hooks/useChat"
import { api, type Thread } from "@/lib/api"

export default function ChatPage() {
  const { threadId } = useParams<{ threadId?: string }>()
  const navigate = useNavigate()
  const [threads, setThreads] = useState<Thread[]>([])
  const [threadsError, setThreadsError] = useState<Error | null>(null)

  useEffect(() => {
    api
      .listThreads()
      .then((loaded) => {
        setThreads(loaded)
        setThreadsError(null)
      })
      .catch((err) => {
        setThreadsError(err instanceof Error ? err : new Error(String(err)))
      })
  }, [])

  const handleThreadCreated = useCallback(
    (thread: Thread) => {
      setThreads((prev) => [thread, ...prev])
      navigate(`/chat/${thread.id}`, { replace: true })
    },
    [navigate]
  )

  const { messages, input, setInput, status, error, submit } = useChat({
    threadId,
    onThreadCreated: handleThreadCreated,
  })

  const handleNewChat = () => navigate("/chat")

  const showEmptyState = messages.length === 0 && status === "idle"

  return (
    <ChatLayout
      threads={threads}
      activeThreadId={threadId}
      onNewChat={handleNewChat}
    >
      {threadsError && (
        <div className="bg-destructive/10 px-4 py-2 text-sm text-destructive">
          {threadsError.message}
        </div>
      )}
      {error && (
        <div className="bg-destructive/10 px-4 py-2 text-sm text-destructive">
          {error.message}
        </div>
      )}
      {showEmptyState ? (
        <EmptyChatState onPromptClick={(prompt) => submit(prompt)} />
      ) : (
        <MessageList messages={messages} isStreaming={status === "streaming"} />
      )}
      <MessageInput
        input={input}
        setInput={setInput}
        onSubmit={() => submit()}
        disabled={status !== "idle"}
      />
    </ChatLayout>
  )
}
