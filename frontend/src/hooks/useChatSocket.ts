import { useRef, useCallback, useEffect } from "react"
import { useChatStore } from "@/stores/chat"

const WS_BASE = import.meta.env.VITE_WS_URL || "ws://localhost:8001"

export function useChatSocket(scenicAreaId: string) {
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectRef = useRef<ReturnType<typeof setTimeout>>(undefined)

  const {
    addMessage,
    setIsLoading,
    addToFrameQueue,
    setCapabilities,
    setWsConnected,
  } = useChatStore()

  const connect = useCallback(() => {
    const ws = new WebSocket(`${WS_BASE}/ws/chat?scenic_area_id=${scenicAreaId}`)

    ws.onopen = () => {
      setWsConnected(true)
    }

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data)

      switch (msg.type) {
        case "connected":
          setCapabilities({
            asr: msg.capabilities?.asr_available ?? false,
            tts: msg.capabilities?.tts_available ?? false,
            avatar: msg.capabilities?.avatar_active ?? false,
          })
          break
        case "message":
          addMessage({
            type: "assistant",
            content: msg.full_text,
            audioUrl: msg.audio_url,
          })
          setIsLoading(false)
          break
        case "video_frame":
          addToFrameQueue(msg.data)
          break
        case "system":
          break
        case "pong":
          break
      }
    }

    ws.onclose = () => {
      setWsConnected(false)
      reconnectRef.current = setTimeout(connect, 3000)
    }

    ws.onerror = () => {
      ws.close()
    }

    wsRef.current = ws
  }, [scenicAreaId, addMessage, setIsLoading, addToFrameQueue, setCapabilities, setWsConnected])

  useEffect(() => {
    connect()
    return () => {
      clearTimeout(reconnectRef.current)
      wsRef.current?.close()
    }
  }, [connect])

  const sendText = useCallback((text: string) => {
    setIsLoading(true)
    addMessage({ type: "user", content: text })
    wsRef.current?.send(JSON.stringify({ type: "text", content: text }))
  }, [addMessage, setIsLoading])

  const sendAudio = useCallback((audioData: ArrayBuffer) => {
    wsRef.current?.send(audioData)
  }, [])

  const sendPing = useCallback(() => {
    wsRef.current?.send(JSON.stringify({ type: "ping" }))
  }, [])

  return { sendText, sendAudio, sendPing }
}
