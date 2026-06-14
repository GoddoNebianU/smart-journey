import { create } from "zustand"
import type { ChatMessage } from "@/types"

export interface ChatStore {
  messages: ChatMessage[]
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
  addMessage: (message: Omit<ChatMessage, "id" | "timestamp">) => void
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
          timestamp: Date.now(),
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
