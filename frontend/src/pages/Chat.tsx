import { useRef, useEffect } from "react"
import { useChatStore, type ChatStore } from "@/stores/chat"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { useChatSocket } from "@/hooks/useChatSocket"
import { MessageList } from "@/components/chat/MessageList"
import { ChatInputBar } from "@/components/chat/ChatInputBar"
import { DigitalHuman } from "@/components/chat/DigitalHuman"
import { FloatingTop, FloatingNav } from "@/components/FloatingBar"

export default function Chat() {
  const { messages, isLoading } = useChatStore()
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
      <ChatInner scenicAreaId={scenicAreaId} messages={messages} isLoading={isLoading} />
      <FloatingTop />
      <FloatingNav />
    </div>
  )
}

function ChatInner({ scenicAreaId, messages, isLoading }: {
  scenicAreaId: string
  messages: ChatStore["messages"]
  isLoading: boolean
}) {
  const { sendText, sendAudio, sendPing } = useChatSocket(scenicAreaId)
  const pingRef = useRef<ReturnType<typeof setInterval>>(undefined)
  const showHuman = useChatStore((s) => s.showHuman)

  useEffect(() => {
    pingRef.current = setInterval(sendPing, 30000)
    return () => clearInterval(pingRef.current)
  }, [sendPing])

  return (
    <div className="flex flex-1 h-screen relative overflow-hidden p-6">
      <DigitalHuman visible={showHuman} />
      <div className="flex-1 flex flex-col relative z-10">
        {showHuman ? <div className="flex-1" /> : <MessageList messages={messages} isLoading={isLoading} />}
        <ChatInputBar onSendText={sendText} onSendAudio={sendAudio} />
      </div>
    </div>
  )
}
