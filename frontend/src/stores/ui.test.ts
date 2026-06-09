import { describe, it, expect } from "vitest"
import { useUIStore } from "./ui"

describe("useUIStore", () => {
  it("starts with default state", () => {
    const s = useUIStore.getState()
    expect(s.sidebarCollapsed).toBe(false)
    expect(s.theme).toBe("light")
  })

  it("toggleSidebar toggles sidebarCollapsed", () => {
    useUIStore.getState().toggleSidebar()
    expect(useUIStore.getState().sidebarCollapsed).toBe(true)
    useUIStore.getState().toggleSidebar()
    expect(useUIStore.getState().sidebarCollapsed).toBe(false)
  })

  it("setTheme changes theme", () => {
    useUIStore.getState().setTheme("dark")
    expect(useUIStore.getState().theme).toBe("dark")
    useUIStore.getState().setTheme("light")
    expect(useUIStore.getState().theme).toBe("light")
  })
})
