import { FileText } from "lucide-react"

import { Button } from "@/components/ui/button"

const STARTER_PROMPTS = [
  "What was Apple's revenue mix in the latest 10-K?",
  "Compare cloud revenue growth for MSFT and GOOGL.",
  "Summarize NVDA's risk factors.",
  "What did AMZN say about operating margin trends?",
]

interface EmptyChatStateProps {
  onPromptClick: (prompt: string) => void
}

export function EmptyChatState({ onPromptClick }: EmptyChatStateProps) {
  return (
    <div className="flex flex-1 flex-col items-center justify-center p-6 text-center">
      <div className="mb-6 flex h-12 w-12 items-center justify-center rounded-full bg-muted">
        <FileText className="h-6 w-6 text-muted-foreground" />
      </div>
      <h1 className="text-2xl font-semibold">Document Copilot</h1>
      <p className="mt-2 max-w-md text-muted-foreground">
        Ask questions about SEC filings. Citations to source passages will
        appear once retrieval is wired in.
      </p>
      <div className="mt-8 grid w-full max-w-md gap-2">
        {STARTER_PROMPTS.map((prompt) => (
          <Button
            key={prompt}
            variant="outline"
            className="h-auto justify-start px-4 py-3 text-left text-sm font-normal"
            onClick={() => onPromptClick(prompt)}
          >
            {prompt}
          </Button>
        ))}
      </div>
    </div>
  )
}
