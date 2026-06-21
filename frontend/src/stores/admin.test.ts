import { describe, it, expect, beforeEach, vi } from "vitest"
import { useAdminStore } from "./admin"

const { mockGet, handleApiError } = vi.hoisted(() => ({
  mockGet: vi.fn(),
  handleApiError: vi.fn(),
}))

vi.mock("@/lib/api", () => ({
  api: { get: mockGet },
}))

vi.mock("@/lib/error", () => ({
  handleApiError,
}))

describe("useAdminStore", () => {
  beforeEach(() => {
    mockGet.mockReset()
    handleApiError.mockReset()
    useAdminStore.setState({
      apiKey: null,
      isAuthenticated: false,
      scenicAreaId: null,
      scenicAreas: [],
    })
  })

  describe("auth", () => {
    it("starts unauthenticated", () => {
      const s = useAdminStore.getState()
      expect(s.isAuthenticated).toBe(false)
      expect(s.apiKey).toBeNull()
    })

    it("login sets apiKey and isAuthenticated", () => {
      useAdminStore.getState().login("test-key")
      const s = useAdminStore.getState()
      expect(s.isAuthenticated).toBe(true)
      expect(s.apiKey).toBe("test-key")
    })

    it("logout clears auth and scenicAreaId", () => {
      useAdminStore.setState({ apiKey: "k", isAuthenticated: true, scenicAreaId: "a1" })
      useAdminStore.getState().logout()
      const s = useAdminStore.getState()
      expect(s.isAuthenticated).toBe(false)
      expect(s.apiKey).toBeNull()
      expect(s.scenicAreaId).toBeNull()
    })

    it("setApiKey updates apiKey without touching isAuthenticated", () => {
      useAdminStore.setState({ apiKey: "old", isAuthenticated: true })
      useAdminStore.getState().setApiKey("new-key")
      const s = useAdminStore.getState()
      expect(s.apiKey).toBe("new-key")
      expect(s.isAuthenticated).toBe(true)
    })

    it("setApiKey can clear apiKey by passing null", () => {
      useAdminStore.setState({ apiKey: "old", isAuthenticated: false })
      useAdminStore.getState().setApiKey(null)
      expect(useAdminStore.getState().apiKey).toBeNull()
    })
  })

  describe("scenic area", () => {
    it("setScenicAreaId sets id when found in scenicAreas", () => {
      useAdminStore.setState({ scenicAreas: [{ id: "a1", name: "A" }, { id: "a2", name: "B" }] })
      useAdminStore.getState().setScenicAreaId("a1")
      expect(useAdminStore.getState().scenicAreaId).toBe("a1")
    })

    it("setScenicAreaId ignores unknown id", () => {
      useAdminStore.setState({ scenicAreas: [{ id: "a1", name: "A" }] })
      useAdminStore.getState().setScenicAreaId("unknown")
      expect(useAdminStore.getState().scenicAreaId).toBeNull()
    })

    it("clearScenicAreaId resets to null", () => {
      useAdminStore.setState({ scenicAreaId: "a1", scenicAreas: [{ id: "a1", name: "A" }] })
      useAdminStore.getState().clearScenicAreaId()
      expect(useAdminStore.getState().scenicAreaId).toBeNull()
    })
  })

  describe("loadScenicAreas", () => {
    it("fetches areas and stores them on success", async () => {
      mockGet.mockResolvedValueOnce({ areas: [{ id: "a1", name: "灵山" }, { id: "a2", name: "太湖" }] })
      useAdminStore.getState().loadScenicAreas()
      await vi.waitFor(() => {
        expect(useAdminStore.getState().scenicAreas).toEqual([
          { id: "a1", name: "灵山" },
          { id: "a2", name: "太湖" },
        ])
      })
      expect(mockGet).toHaveBeenCalledWith("/scenic-areas")
      expect(handleApiError).not.toHaveBeenCalled()
    })

    it("stores empty array when response has no areas field", async () => {
      mockGet.mockResolvedValueOnce({})
      useAdminStore.setState({ scenicAreas: [{ id: "old", name: "old" }] })
      useAdminStore.getState().loadScenicAreas()
      await vi.waitFor(() => {
        expect(useAdminStore.getState().scenicAreas).toEqual([])
      })
    })

    it("stores empty array when areas is null", async () => {
      mockGet.mockResolvedValueOnce({ areas: null })
      useAdminStore.getState().loadScenicAreas()
      await vi.waitFor(() => {
        expect(useAdminStore.getState().scenicAreas).toEqual([])
      })
    })

    it("invokes handleApiError and keeps existing state on failure", async () => {
      const err = new Error("network error")
      mockGet.mockRejectedValueOnce(err)
      useAdminStore.setState({ scenicAreas: [{ id: "keep", name: "kept" }] })
      useAdminStore.getState().loadScenicAreas()
      await vi.waitFor(() => {
        expect(handleApiError).toHaveBeenCalledWith(err, "加载景区列表失败")
      })
      expect(useAdminStore.getState().scenicAreas).toEqual([{ id: "keep", name: "kept" }])
    })
  })
})
