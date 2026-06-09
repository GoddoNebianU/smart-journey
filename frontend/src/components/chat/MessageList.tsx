import { MessageBubble } from "./MessageBubble"
import { useScenicAreaStore } from "../../stores/scenicArea"

interface Message {
  id: string
  type: "user" | "assistant"
  content: string
  timestamp: Date
  audioUrl?: string
}

interface MessageListProps {
  messages: Message[]
  isLoading: boolean
}

export function MessageList({ messages, isLoading }: MessageListProps) {
  const { scenicAreaId, scenicAreas } = useScenicAreaStore()
  const currentArea = scenicAreas.find((a) => a.id === scenicAreaId)
  const areaName = currentArea?.name ?? "景区"

  return (
    <div className="flex-1 overflow-y-auto space-y-4 p-4">
      {messages.length === 0 && (
        <div className="text-center text-muted-foreground py-20">
          <p className="text-lg">👋 你好！我是{areaName}的AI导览助手，请问有什么可以帮您的？</p>
        </div>
      )}
      {messages.map((msg, idx) => (
        <MessageBubble 
          key={msg.id} 
          type={msg.type} 
          content={msg.content} 
          audioUrl={msg.audioUrl}
          isLatest={msg.type === "assistant" && idx === messages.length - 1 && !isLoading}
        />
      ))}
      {isLoading && (
        <div className="flex justify-start">
          <div className="bg-muted rounded-lg px-4 py-2">
            <span className="animate-pulse">...</span>
          </div>
        </div>
      )}
    </div>
  )
}
