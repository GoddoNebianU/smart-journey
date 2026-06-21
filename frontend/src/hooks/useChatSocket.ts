import { useRef, useCallback, useEffect } from "react"
import { useChatStore } from "@/stores/chat"

const WS_BASE = import.meta.env.VITE_WS_URL || "ws://localhost:8001"

const RECONNECT_INITIAL_MS = 1000
const RECONNECT_MAX_MS = 30000

interface IncomingMessage {
  type?: string
  capabilities?: {
    asr_available?: boolean
    tts_available?: boolean
    avatar_active?: boolean
  }
  full_text?: string
  audio_url?: string
  data?: string
}

export function useChatSocket(scenicAreaId: string) {
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectRef = useRef<ReturnType<typeof setTimeout>>(undefined)
  const reconnectAttemptRef = useRef(0)
  const closedByUnmountRef = useRef(false)

  const connect = useCallback(() => {
    const ws = new WebSocket(`${WS_BASE}/ws/chat?scenic_area_id=${scenicAreaId}`)

    ws.onopen = () => {
      reconnectAttemptRef.current = 0
      useChatStore.getState().setWsConnected(true)
    }

    ws.onmessage = (event) => {
      let msg: IncomingMessage
      try {
        msg = JSON.parse(event.data as string) as IncomingMessage
      } catch (err) {
        console.error("Failed to parse WebSocket message:", err, event.data)
        return
      }

      switch (msg.type) {
        case "connected":
          useChatStore.getState().setCapabilities({
            asr: msg.capabilities?.asr_available ?? false,
            tts: msg.capabilities?.tts_available ?? false,
            avatar: msg.capabilities?.avatar_active ?? false,
          })
          break
        case "message":
          useChatStore.getState().addMessage({
            type: "assistant",
            content: msg.full_text ?? "",
            audioUrl: msg.audio_url,
          })
          useChatStore.getState().setIsLoading(false)
          break
        case "video_frame":
          if (msg.data) {
            useChatStore.getState().addToFrameQueue(msg.data)
          }
          break
        case "system":
          break
        case "pong":
          break
      }
    }

    ws.onclose = () => {
      useChatStore.getState().setWsConnected(false)
      if (closedByUnmountRef.current) return
      const attempt = reconnectAttemptRef.current
      reconnectAttemptRef.current += 1
      const delay = Math.min(
        RECONNECT_INITIAL_MS * 2 ** attempt,
        RECONNECT_MAX_MS,
      )
      reconnectRef.current = setTimeout(connect, delay)
    }

    ws.onerror = () => {
      ws.close()
    }

    wsRef.current = ws
  }, [scenicAreaId])

  useEffect(() => {
    closedByUnmountRef.current = false
    connect()
    return () => {
      closedByUnmountRef.current = true
      clearTimeout(reconnectRef.current)
      wsRef.current?.close()
    }
  }, [connect])

  const sendText = useCallback((text: string) => {
    const store = useChatStore.getState()
    store.setIsLoading(true)
    store.addMessage({ type: "user", content: text })
    wsRef.current?.send(JSON.stringify({ type: "text", content: text }))
  }, [])

  const sendAudio = useCallback((audioData: ArrayBuffer) => {
    wsRef.current?.send(audioData)
  }, [])

  const sendPing = useCallback(() => {
    wsRef.current?.send(JSON.stringify({ type: "ping" }))
  }, [])

  return { sendText, sendAudio, sendPing }
}
