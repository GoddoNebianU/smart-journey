import { useRef, useEffect } from "react"
import { useChatStore, type ChatStore } from "@/stores/chat"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { useChatSocket } from "@/hooks/useChatSocket"
import { MessageList } from "@/components/chat/MessageList"
import { ChatInputBar } from "@/components/chat/ChatInputBar"
import { DigitalHuman } from "@/components/chat/DigitalHuman"

export default function Chat() {
  const { messages, isLoading, wsConnected } = useChatStore()
  const { scenicAreaId } = useScenicAreaStore()

  if (!scenicAreaId) {
    return (
      <div className="flex items-center justify-center h-[calc(100vh-8rem)]">
        <p className="text-muted-foreground">正在加载景区信息...</p>
      </div>
    )
  }

  return <ChatInner scenicAreaId={scenicAreaId} messages={messages} isLoading={isLoading} wsConnected={wsConnected} />
}

function ChatInner({ scenicAreaId, messages, isLoading, wsConnected }: {
  scenicAreaId: string
  messages: ChatStore["messages"]
  isLoading: boolean
  wsConnected: boolean
}) {
  const { sendText, sendAudio, sendPing } = useChatSocket(scenicAreaId)
  const pingRef = useRef<ReturnType<typeof setInterval>>(undefined)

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

        <MessageList messages={messages} isLoading={isLoading} />
        <ChatInputBar onSendText={sendText} onSendAudio={sendAudio} />
      </div>

      <div className="w-80 border-l pl-4">
        <DigitalHuman />
      </div>
    </div>
  )
}
