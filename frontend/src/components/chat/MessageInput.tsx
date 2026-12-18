import { Send } from "lucide-react"

import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"

interface MessageInputProps {
  input: string
  setInput: (value: string) => void
  onSubmit: () => void
  disabled: boolean
}

export function MessageInput({
  input,
  setInput,
  onSubmit,
  disabled,
}: MessageInputProps) {
  const handleKeyDown = (event: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault()
      onSubmit()
    }
  }

  return (
    <div className="border-t bg-background p-4">
      <div className="mx-auto flex max-w-3xl items-end gap-2">
        <Textarea
          value={input}
          onChange={(event) => setInput(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about a filing..."
          disabled={disabled}
          rows={1}
          className="min-h-[48px] resize-none py-3"
        />
        <Button
          onClick={onSubmit}
          disabled={disabled || !input.trim()}
          size="icon"
          className="h-12 w-12 shrink-0"
        >
          <Send className="h-4 w-4" />
        </Button>
      </div>
    </div>
  )
}
