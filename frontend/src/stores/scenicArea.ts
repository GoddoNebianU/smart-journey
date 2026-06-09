import { create } from "zustand"
import { persist } from "zustand/middleware"

interface ScenicArea {
  id: string
  name: string
  description: string
  attraction_count: number
}

interface ScenicAreaStore {
  scenicAreaId: string | null
  scenicAreas: ScenicArea[]
  setScenicAreaId: (id: string) => void
  setScenicAreas: (areas: ScenicArea[]) => void
  clearScenicAreaId: () => void
}

export const useScenicAreaStore = create<ScenicAreaStore>()(
  persist(
    (set) => ({
      scenicAreaId: null,
      scenicAreas: [],
      setScenicAreaId: (id) => set({ scenicAreaId: id }),
      setScenicAreas: (areas) => set({ scenicAreas: areas }),
      clearScenicAreaId: () => set({ scenicAreaId: null }),
    }),
    { name: "scenic-area" }
  )
)
