import { describe, it, expect } from "vitest"
import { useScenicAreaStore } from "./scenicArea"

describe("useScenicAreaStore", () => {
  it("starts with empty state", () => {
    const s = useScenicAreaStore.getState()
    expect(s.scenicAreaId).toBeNull()
    expect(s.scenicAreas).toEqual([])
  })

  it("setScenicAreas stores area list", () => {
    const areas = [{ id: "a1", name: "A", description: "desc", attraction_count: 5 }]
    useScenicAreaStore.getState().setScenicAreas(areas)
    expect(useScenicAreaStore.getState().scenicAreas).toEqual(areas)
  })

  it("setScenicAreaId selects an area", () => {
    useScenicAreaStore.getState().setScenicAreaId("a1")
    expect(useScenicAreaStore.getState().scenicAreaId).toBe("a1")
  })

  it("clearScenicAreaId resets selection", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1" })
    useScenicAreaStore.getState().clearScenicAreaId()
    expect(useScenicAreaStore.getState().scenicAreaId).toBeNull()
  })
})
