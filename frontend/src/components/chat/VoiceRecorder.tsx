import { useState, useRef, useCallback } from "react"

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

  const handleKeyDown = useCallback((e: React.KeyboardEvent<HTMLButtonElement>) => {
    if (e.repeat) return
    if (e.key === " " || e.key === "Enter") {
      e.preventDefault()
      void startRecording()
    }
  }, [startRecording])

  const handleKeyUp = useCallback((e: React.KeyboardEvent<HTMLButtonElement>) => {
    if (e.key === " " || e.key === "Enter") {
      e.preventDefault()
      stopRecording()
    }
  }, [stopRecording])

  const baseClass =
    "inline-flex h-9 items-center justify-center whitespace-nowrap rounded-md px-3 text-sm font-medium ring-offset-background transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50"

  const variantClass = recording
    ? "bg-destructive text-destructive-foreground hover:bg-destructive/90"
    : "border border-input bg-background hover:bg-accent hover:text-accent-foreground"

  return (
    <button
      type="button"
      className={`${baseClass} ${variantClass}`}
      aria-label={recording ? "正在录音，松开停止" : "按住说话"}
      aria-pressed={recording}
      onMouseDown={startRecording}
      onMouseUp={stopRecording}
      onTouchStart={startRecording}
      onTouchEnd={stopRecording}
      onKeyDown={handleKeyDown}
      onKeyUp={handleKeyUp}
    >
      {recording ? "松开停止" : "按住说话"}
    </button>
  )
}
