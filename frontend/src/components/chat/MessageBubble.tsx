import { useRef, useEffect } from "react"
import { useChatStore } from "@/stores/chat"

interface MessageBubbleProps {
  type: "user" | "assistant"
  content: string
  audioUrl?: string
  isLatest?: boolean
}

export function MessageBubble({ type, content, audioUrl, isLatest }: MessageBubbleProps) {
  const audioRef = useRef<HTMLAudioElement>(null)
  const playedRef = useRef(false)
  const currentVideoUrl = useChatStore((s) => s.currentVideoUrl)

  useEffect(() => {
    if (audioUrl && isLatest && !currentVideoUrl && audioRef.current && !playedRef.current) {
      playedRef.current = true
      audioRef.current.play().catch(() => {})
    }
  }, [audioUrl, isLatest, currentVideoUrl])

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
            ref={audioRef}
            className="hidden"
            src={audioUrl}
            onPlay={() => useChatStore.getState().setIsPlaying(true)}
            onPause={() => useChatStore.getState().setIsPlaying(false)}
            onEnded={() => useChatStore.getState().setIsPlaying(false)}
          />
        )}
      </div>
    </div>
  )
}
