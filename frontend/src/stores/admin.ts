import { create } from "zustand"

interface AdminStore {
  apiKey: string | null
  isAuthenticated: boolean
  login: (apiKey: string) => void
  logout: () => void
  setApiKey: (apiKey: string | null) => void
}

export const useAdminStore = create<AdminStore>((set) => ({
  apiKey: null,
  isAuthenticated: false,
  login: (apiKey) => set({ apiKey, isAuthenticated: true }),
  logout: () => set({ apiKey: null, isAuthenticated: false }),
  setApiKey: (apiKey) => set({ apiKey }),
}))