import { create } from "zustand"

interface Message {
  id: string
  type: "user" | "assistant"
  content: string
  timestamp: Date
  audioUrl?: string
}

export interface ChatStore {
  messages: Message[]
  isLoading: boolean
  isRecording: boolean
  isPlaying: boolean
  frameQueue: string[]
  capabilities: {
    asr: boolean
    tts: boolean
    avatar: boolean
  }
  wsConnected: boolean
  showHuman: boolean
  addMessage: (message: Omit<Message, "id" | "timestamp">) => void
  setIsLoading: (isLoading: boolean) => void
  setIsRecording: (isRecording: boolean) => void
  setIsPlaying: (isPlaying: boolean) => void
  addToFrameQueue: (frame: string) => void
  setCapabilities: (capabilities: ChatStore["capabilities"]) => void
  setWsConnected: (connected: boolean) => void
  setShowHuman: (show: boolean) => void
  clearMessages: () => void
}

export const useChatStore = create<ChatStore>((set) => ({
  messages: [],
  isLoading: false,
  isRecording: false,
  isPlaying: false,
  frameQueue: [],
  capabilities: {
    asr: false,
    tts: false,
    avatar: false,
  },
  wsConnected: false,
  showHuman: false,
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
  setIsLoading: (isLoading) => set({ isLoading }),
  setIsRecording: (isRecording) => set({ isRecording }),
  setIsPlaying: (isPlaying) => set({ isPlaying }),
  addToFrameQueue: (frame) =>
    set((state) => ({ frameQueue: [...state.frameQueue, frame] })),
  setCapabilities: (capabilities) => set({ capabilities }),
  setWsConnected: (wsConnected) => set({ wsConnected }),
  setShowHuman: (showHuman) => set({ showHuman }),
  clearMessages: () => set({ messages: [] }),
}))