import { useState, useRef, useCallback } from "react"
import { Button } from "@/components/ui/button"

interface VoiceRecorderProps {
  onRecorded: (audioData: ArrayBuffer) => void
}

export function VoiceRecorder({ onRecorded }: VoiceRecorderProps) {
  const [recording, setRecording] = useState(false)
  const mediaRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])

  const startRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const recorder = new MediaRecorder(stream)
      chunksRef.current = []

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data)
      }

      recorder.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop())
        const blob = new Blob(chunksRef.current, { type: "audio/webm" })
        const buffer = await blob.arrayBuffer()
        onRecorded(buffer)
      }

      mediaRef.current = recorder
      recorder.start()
      setRecording(true)
    } catch {
      console.error("Microphone access denied")
    }
  }, [onRecorded])

  const stopRecording = useCallback(() => {
    mediaRef.current?.stop()
    setRecording(false)
  }, [])

  return (
    <Button
      type="button"
      variant={recording ? "destructive" : "outline"}
      size="sm"
      onMouseDown={startRecording}
      onMouseUp={stopRecording}
      onTouchStart={startRecording}
      onTouchEnd={stopRecording}
    >
      {recording ? "🔴 松开停止" : "🎙️ 按住说话"}
    </Button>
  )
}
