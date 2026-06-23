import { VoiceRecorder } from "./VoiceRecorder"

interface ChatInputBarProps {
  onSendText: (text: string) => void
  onSendAudio: (data: ArrayBuffer) => void
}

export function ChatInputBar({ onSendText, onSendAudio }: ChatInputBarProps) {
  const handleSend = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const text = form.get("message") as string
    if (text?.trim()) {
      onSendText(text.trim())
      e.currentTarget.reset()
    }
  }

  return (
    <form onSubmit={handleSend} className="flex gap-2 p-4 items-center">
      <input
        name="message"
        className="flex-1 rounded-md border border-input bg-muted px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
        placeholder="输入您的问题..."
        autoComplete="off"
      />
      <VoiceRecorder onRecorded={onSendAudio} />
      <button
        type="submit"
        className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90"
      >
        发送
      </button>
    </form>
  )
}
