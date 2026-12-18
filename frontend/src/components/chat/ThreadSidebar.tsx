import { LogOut, SquarePen } from "lucide-react"
import { useNavigate } from "react-router-dom"

import { Button } from "@/components/ui/button"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Separator } from "@/components/ui/separator"
import { cn } from "@/lib/utils"
import { supabase } from "@/lib/supabase"
import type { Thread } from "@/lib/api"

interface ThreadSidebarProps {
  threads: Thread[]
  activeThreadId?: string
  onNewChat: () => void
}

export function ThreadSidebar({
  threads,
  activeThreadId,
  onNewChat,
}: ThreadSidebarProps) {
  const navigate = useNavigate()

  return (
    <aside className="flex w-72 flex-col border-r bg-sidebar">
      <div className="flex items-center justify-between p-4">
        <h2 className="font-semibold">Chats</h2>
        <Button variant="ghost" size="icon" onClick={onNewChat}>
          <SquarePen className="h-4 w-4" />
        </Button>
      </div>
      <Separator />
      <ScrollArea className="flex-1 px-3 py-2">
        {threads.length === 0 ? (
          <p className="px-3 py-2 text-sm text-muted-foreground">
            No conversations yet.
          </p>
        ) : (
          <ul className="space-y-1">
            {threads.map((thread) => (
              <li key={thread.id}>
                <button
                  onClick={() => navigate(`/chat/${thread.id}`)}
                  className={cn(
                    "w-full rounded-md px-3 py-2 text-left text-sm transition-colors",
                    activeThreadId === thread.id
                      ? "bg-sidebar-accent text-sidebar-accent-foreground"
                      : "text-sidebar-foreground hover:bg-sidebar-accent/50"
                  )}
                >
                  <span className="line-clamp-1">
                    {thread.title ?? "New chat"}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </ScrollArea>
      <Separator />
      <div className="p-3">
        <Button
          variant="ghost"
          className="w-full justify-start text-sidebar-foreground"
          onClick={() => supabase.auth.signOut()}
        >
          <LogOut className="mr-2 h-4 w-4" />
          Sign out
        </Button>
      </div>
    </aside>
  )
}
