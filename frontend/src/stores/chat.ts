import { create } from "zustand"
import type { ChatMessage } from "@/types"

export interface ChatStore {
  messages: ChatMessage[]
  isLoading: boolean
  isRecording: boolean
  isPlaying: boolean
  capabilities: {
    asr: boolean
    tts: boolean
    avatar: boolean
  }
  wsConnected: boolean
  showHuman: boolean
  currentVideoUrl: string | null
  addMessage: (message: Omit<ChatMessage, "id" | "timestamp">) => void
  setIsLoading: (isLoading: boolean) => void
  setIsRecording: (isRecording: boolean) => void
  setIsPlaying: (isPlaying: boolean) => void
  setCapabilities: (capabilities: ChatStore["capabilities"]) => void
  setWsConnected: (connected: boolean) => void
  setShowHuman: (showHuman: boolean) => void
  setCurrentVideoUrl: (url: string | null) => void
  clearMessages: () => void
}

export const useChatStore = create<ChatStore>((set) => ({
  messages: [],
  isLoading: false,
  isRecording: false,
  isPlaying: false,
  capabilities: {
    asr: false,
    tts: false,
    avatar: false,
  },
  wsConnected: false,
  showHuman: true,
  currentVideoUrl: null,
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
  setCapabilities: (capabilities) => set({ capabilities }),
  setWsConnected: (wsConnected) => set({ wsConnected }),
  setShowHuman: (showHuman) => set({ showHuman }),
  setCurrentVideoUrl: (currentVideoUrl) => set({ currentVideoUrl }),
  clearMessages: () => set({ messages: [], currentVideoUrl: null }),
}))
