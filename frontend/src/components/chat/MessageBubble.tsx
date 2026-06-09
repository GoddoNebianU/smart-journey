interface MessageBubbleProps {
  type: "user" | "assistant"
  content: string
  audioUrl?: string
  isLatest?: boolean
}

export function MessageBubble({ type, content, audioUrl, isLatest }: MessageBubbleProps) {
  return (
    <div className={`flex ${type === "user" ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[70%] rounded-lg px-4 py-2 ${
          type === "user"
            ? "bg-primary text-primary-foreground"
            : "bg-muted"
        }`}
      >
        <p className="whitespace-pre-wrap">{content}</p>
        {audioUrl && (
          <audio 
            controls 
            className="mt-2 max-w-full" 
            src={audioUrl} 
            autoPlay={isLatest}
          />
        )}
      </div>
    </div>
  )
}
