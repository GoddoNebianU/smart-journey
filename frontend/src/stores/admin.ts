import { create } from "zustand"
import { api } from "@/lib/api"
import type { ScenicArea } from "@/types"

type ScenicAreaInfo = Pick<ScenicArea, "id" | "name">

interface AdminStore {
  apiKey: string | null
  isAuthenticated: boolean
  login: (apiKey: string) => void
  logout: () => void
  setApiKey: (apiKey: string | null) => void

  scenicAreaId: string | null
  scenicAreas: ScenicAreaInfo[]
  setScenicAreaId: (id: string) => void
  clearScenicAreaId: () => void
  loadScenicAreas: () => void
}

export const useAdminStore = create<AdminStore>((set, get) => ({
  apiKey: null,
  isAuthenticated: false,
  login: (apiKey) => set({ apiKey, isAuthenticated: true }),
  logout: () => set({ apiKey: null, isAuthenticated: false, scenicAreaId: null }),
  setApiKey: (apiKey) => set({ apiKey }),

  scenicAreaId: null,
  scenicAreas: [],
  setScenicAreaId: (id) => {
    if (get().scenicAreas.find((a) => a.id === id)) {
      set({ scenicAreaId: id })
    }
  },
  clearScenicAreaId: () => set({ scenicAreaId: null }),
  loadScenicAreas: () => {
    api.get<{ areas: ScenicAreaInfo[] }>("/scenic-areas").then((data) => {
      set({ scenicAreas: data.areas || [] })
    }).catch(() => {})
  },
}))
