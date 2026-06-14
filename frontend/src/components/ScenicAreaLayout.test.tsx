import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen } from "@testing-library/react"
import { MemoryRouter, Routes as RouterRoutes, Route } from "react-router-dom"
import ScenicAreaLayout from "./ScenicAreaLayout"

// Mock FloatingBar 以隔离测试（其内部依赖 store/路由）
vi.mock("@/components/FloatingBar", () => ({
  FloatingTop: () => <div data-testid="floating-top">FloatingTop</div>,
  FloatingNav: () => <div data-testid="floating-nav">FloatingNav</div>,
}))

function renderLayoutAt(initialPath: string) {
  return render(
    <MemoryRouter initialEntries={[initialPath]}>
      <RouterRoutes>
        <Route element={<ScenicAreaLayout />}>
          <Route path="/chat" element={<div>Chat Page Content</div>} />
          <Route path="/routes" element={<div>Routes Page Content</div>} />
          <Route path="/routes/:id" element={<div>Route Detail Content</div>} />
        </Route>
      </RouterRoutes>
    </MemoryRouter>
  )
}

describe("ScenicAreaLayout", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it("renders child page via Outlet", () => {
    renderLayoutAt("/chat")
    expect(screen.getByText("Chat Page Content")).toBeInTheDocument()
  })

  it("renders FloatingTop component", () => {
    renderLayoutAt("/chat")
    expect(screen.getByTestId("floating-top")).toBeInTheDocument()
  })

  it("renders FloatingNav component", () => {
    renderLayoutAt("/chat")
    expect(screen.getByTestId("floating-nav")).toBeInTheDocument()
  })

  it("renders routes page content at /routes path", () => {
    renderLayoutAt("/routes")
    expect(screen.getByText("Routes Page Content")).toBeInTheDocument()
  })

  it("renders route detail content at /routes/:id path", () => {
    renderLayoutAt("/routes/r1")
    expect(screen.getByText("Route Detail Content")).toBeInTheDocument()
  })

  it("applies slide animation class for top-level routes", () => {
    renderLayoutAt("/chat")
    const animated = document.querySelector(".animate-slide-in-from-right, .animate-slide-in-from-left")
    expect(animated).toBeInTheDocument()
  })

  it("does not apply slide animation on detail pages (/routes/:id)", () => {
    renderLayoutAt("/routes/r1")
    const animated = document.querySelector(".animate-slide-in-from-right, .animate-slide-in-from-left")
    expect(animated).not.toBeInTheDocument()
  })
})
