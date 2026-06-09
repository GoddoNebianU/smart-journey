import { useRef, useEffect, useState } from "react"
import { useChatStore, type ChatStore } from "@/stores/chat"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { useChatSocket } from "@/hooks/useChatSocket"
import { MessageList } from "@/components/chat/MessageList"
import { ChatInputBar } from "@/components/chat/ChatInputBar"
import { DigitalHuman } from "@/components/chat/DigitalHuman"
import { FloatingTop, FloatingNav } from "@/components/FloatingBar"

export default function Chat() {
  const { messages, isLoading, wsConnected } = useChatStore()
  const { scenicAreaId } = useScenicAreaStore()

  if (!scenicAreaId) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <p className="text-muted-foreground">正在加载景区信息...</p>
      </div>
    )
  }

  return (
    <div className="flex min-h-screen">
      <ChatInner scenicAreaId={scenicAreaId} messages={messages} isLoading={isLoading} wsConnected={wsConnected} />
      <FloatingTop />
      <FloatingNav />
    </div>
  )
}

function ChatInner({ scenicAreaId, messages, isLoading, wsConnected }: {
  scenicAreaId: string
  messages: ChatStore["messages"]
  isLoading: boolean
  wsConnected: boolean
}) {
  const { sendText, sendAudio, sendPing } = useChatSocket(scenicAreaId)
  const pingRef = useRef<ReturnType<typeof setInterval>>(undefined)
  const [showHuman, setShowHuman] = useState(false)

  useEffect(() => {
    pingRef.current = setInterval(sendPing, 30000)
    return () => clearInterval(pingRef.current)
  }, [sendPing])

  return (
    <div className="flex flex-1 h-screen relative overflow-hidden p-6">
      <DigitalHuman visible={showHuman} />
      <div className="flex-1 flex flex-col relative z-10">
        <div className="flex items-center justify-end mb-4">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setShowHuman((v) => !v)}
              className={`rounded-full px-3 py-1.5 text-sm transition-colors ${
                showHuman
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:text-foreground border border-border"
              }`}
              title={showHuman ? "显示聊天记录" : "隐藏聊天记录，查看数字人"}
            >
              👁 {showHuman ? "显示聊天" : "沉浸模式"}
            </button>
            <span className={`text-sm ${wsConnected ? "text-green-500" : "text-red-500"}`}>
              {wsConnected ? "已连接" : "未连接"}
            </span>
          </div>
        </div>

        {!showHuman && <MessageList messages={messages} isLoading={isLoading} />}
        <ChatInputBar onSendText={sendText} onSendAudio={sendAudio} />
      </div>
    </div>
  )
}
