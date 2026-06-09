import { describe, it, expect, beforeEach } from "vitest"
import { useAdminStore } from "./admin"

describe("useAdminStore", () => {
  beforeEach(() => {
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
})
