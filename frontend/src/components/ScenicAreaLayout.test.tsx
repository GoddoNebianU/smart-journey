import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, fireEvent, waitFor } from "@testing-library/react"
import { MemoryRouter, Routes as RouterRoutes, Route, Link } from "react-router-dom"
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
          <Route path="/chat" element={<><div>Chat Page Content</div><Link to="/routes">go-routes</Link></>} />
          <Route path="/routes" element={<><div>Routes Page Content</div><Link to="/chat">go-chat</Link></>} />
          <Route path="/routes/:id" element={<><div>Route Detail Content</div><Link to="/chat">go-chat-from-detail</Link></>} />
        </Route>
      </RouterRoutes>
    </MemoryRouter>
  )
}

function getAnimatedClass(): string | null {
  const el = document.querySelector("[class*='animate-slide-in-from']")
  if (!el) return null
  const match = el.className.match(/animate-slide-in-from-(?:right|left)/)
  return match ? match[0] : null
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

  it("plays from-left animation when navigating back from routes to chat", async () => {
    renderLayoutAt("/routes")
    expect(getAnimatedClass()).toBe("animate-slide-in-from-right")

    fireEvent.click(screen.getByText("go-chat"))

    await waitFor(() => {
      expect(getAnimatedClass()).toBe("animate-slide-in-from-left")
    })
  })

  it("plays from-right animation when navigating forward from chat to routes", async () => {
    renderLayoutAt("/chat")
    fireEvent.click(screen.getByText("go-routes"))

    await waitFor(() => {
      expect(getAnimatedClass()).toBe("animate-slide-in-from-right")
    })
  })

  it("reverses animation direction when navigating back then forward", async () => {
    renderLayoutAt("/routes")
    expect(getAnimatedClass()).toBe("animate-slide-in-from-right")

    fireEvent.click(screen.getByText("go-chat"))
    await waitFor(() => {
      expect(getAnimatedClass()).toBe("animate-slide-in-from-left")
    })

    fireEvent.click(screen.getByText("go-routes"))
    await waitFor(() => {
      expect(getAnimatedClass()).toBe("animate-slide-in-from-right")
    })
  })

  it("re-applies slide animation when leaving detail page back to chat", async () => {
    renderLayoutAt("/routes/r1")
    expect(getAnimatedClass()).toBeNull()

    fireEvent.click(screen.getByText("go-chat-from-detail"))
    await waitFor(() => {
      expect(getAnimatedClass()).not.toBeNull()
    })
  })

  it("does not change direction when navigating between unknown routes", async () => {
    renderLayoutAt("/chat")
    const initialClass = getAnimatedClass()
    expect(initialClass).toBe("animate-slide-in-from-right")

    fireEvent.click(screen.getByText("go-routes"))
    await waitFor(() => {
      expect(getAnimatedClass()).toBe("animate-slide-in-from-right")
    })
  })
})
