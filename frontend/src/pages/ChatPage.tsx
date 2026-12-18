import { Button } from "@/components/ui/button"
import { useAuth } from "@/hooks/useAuth"
import { supabase } from "@/lib/supabase"

export default function ChatPage() {
  const { user } = useAuth()

  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-4 p-4">
      <h1 className="text-2xl font-semibold">Document Copilot</h1>
      <p className="text-muted-foreground">
        Signed in as {user?.email ?? user?.id}
      </p>
      <Button
        variant="outline"
        onClick={() => supabase.auth.signOut()}
      >
        Sign out
      </Button>
    </div>
  )
}
