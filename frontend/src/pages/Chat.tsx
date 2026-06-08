import { useRef, useEffect } from "react"
import { useChatStore } from "@/stores/chat"
import { useChatSocket } from "@/hooks/useChatSocket"
import { MessageList } from "@/components/chat/MessageList"
import { ChatInput } from "@/components/chat/ChatInput"
import { DigitalHuman } from "@/components/chat/DigitalHuman"

export default function Chat() {
  const { messages, isStreaming, wsConnected } = useChatStore()
  const { sendText, sendAudio, sendPing } = useChatSocket("lingshan")
  const pingRef = useRef<ReturnType<typeof setInterval>>()

  useEffect(() => {
    pingRef.current = setInterval(sendPing, 30000)
    return () => clearInterval(pingRef.current)
  }, [sendPing])

  return (
    <div className="flex h-[calc(100vh-8rem)] gap-4">
      <div className="flex-1 flex flex-col">
        <div className="flex items-center justify-between mb-4">
          <h1 className="text-2xl font-bold">智能导览助手</h1>
          <span className={`text-sm ${wsConnected ? "text-green-500" : "text-red-500"}`}>
            {wsConnected ? "已连接" : "未连接"}
          </span>
        </div>

        <MessageList messages={messages} isStreaming={isStreaming} />
        <ChatInput onSendText={sendText} onSendAudio={sendAudio} />
      </div>

      <div className="w-80 border-l pl-4">
        <DigitalHuman />
      </div>
    </div>
  )
}
