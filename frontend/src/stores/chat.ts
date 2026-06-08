import { create } from "zustand"

interface Message {
  id: string
  type: "user" | "assistant"
  content: string
  timestamp: Date
  audio?: string
}

interface ChatStore {
  messages: Message[]
  isStreaming: boolean
  isRecording: boolean
  isPlaying: boolean
  audioQueue: string[]
  frameQueue: string[]
  capabilities: {
    asr: boolean
    tts: boolean
    avatar: boolean
  }
  wsConnected: boolean
  addMessage: (message: Omit<Message, "id" | "timestamp">) => void
  setIsStreaming: (isStreaming: boolean) => void
  setIsRecording: (isRecording: boolean) => void
  setIsPlaying: (isPlaying: boolean) => void
  addToAudioQueue: (audio: string) => void
  addToFrameQueue: (frame: string) => void
  setCapabilities: (capabilities: ChatStore["capabilities"]) => void
  setWsConnected: (connected: boolean) => void
  clearMessages: () => void
}

export const useChatStore = create<ChatStore>((set) => ({
  messages: [],
  isStreaming: false,
  isRecording: false,
  isPlaying: false,
  audioQueue: [],
  frameQueue: [],
  capabilities: {
    asr: false,
    tts: false,
    avatar: false,
  },
  wsConnected: false,
  addMessage: (message) =>
    set((state) => ({
      messages: [
        ...state.messages,
        {
          ...message,
          id: Date.now().toString(),
          timestamp: new Date(),
        },
      ],
    })),
  setIsStreaming: (isStreaming) => set({ isStreaming }),
  setIsRecording: (isRecording) => set({ isRecording }),
  setIsPlaying: (isPlaying) => set({ isPlaying }),
  addToAudioQueue: (audio) =>
    set((state) => ({ audioQueue: [...state.audioQueue, audio] })),
  addToFrameQueue: (frame) =>
    set((state) => ({ frameQueue: [...state.frameQueue, frame] })),
  setCapabilities: (capabilities) => set({ capabilities }),
  setWsConnected: (wsConnected) => set({ wsConnected }),
  clearMessages: () => set({ messages: [] }),
}))