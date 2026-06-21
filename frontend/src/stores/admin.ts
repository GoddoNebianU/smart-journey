import { create } from "zustand"
import { persist } from "zustand/middleware"
import { api } from "@/lib/api"
import { handleApiError } from "@/lib/error"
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

export const useAdminStore = create<AdminStore>()(
  persist(
    (set, get) => ({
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
        }).catch((err) => handleApiError(err, "加载景区列表失败"))
      },
    }),
    {
      name: "admin-auth",
      partialize: (s) => ({
        apiKey: s.apiKey,
        isAuthenticated: s.isAuthenticated,
      }),
    },
  ),
)
