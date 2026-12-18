import type { Thread } from "@/lib/api"

import { ThreadSidebar } from "./ThreadSidebar"

interface ChatLayoutProps {
  threads: Thread[]
  activeThreadId?: string
  onNewChat: () => void
  children: React.ReactNode
}

export function ChatLayout({
  threads,
  activeThreadId,
  onNewChat,
  children,
}: ChatLayoutProps) {
  return (
    <div className="flex h-screen w-full overflow-hidden">
      <ThreadSidebar
        threads={threads}
        activeThreadId={activeThreadId}
        onNewChat={onNewChat}
      />
      <main className="flex flex-1 flex-col bg-background">{children}</main>
    </div>
  )
}
