export function StreamingIndicator() {
  return (
    <div className="flex items-center gap-1.5 text-muted-foreground">
      <span
        className="h-2 w-2 animate-bounce rounded-full bg-current"
        style={{ animationDelay: "0ms" }}
      />
      <span
        className="h-2 w-2 animate-bounce rounded-full bg-current"
        style={{ animationDelay: "150ms" }}
      />
      <span
        className="h-2 w-2 animate-bounce rounded-full bg-current"
        style={{ animationDelay: "300ms" }}
      />
      <span className="ml-1 text-xs">Thinking</span>
    </div>
  )
}
