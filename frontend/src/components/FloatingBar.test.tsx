import { describe, it, expect, beforeEach } from "vitest"
import { render, screen } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { FloatingTop, FloatingNav } from "./FloatingBar"
import { useScenicAreaStore } from "@/stores/scenicArea"

describe("FloatingTop", () => {
  beforeEach(() => {
    useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })
  })

  it("renders nothing when no scenic area selected", () => {
    const { container } = render(<MemoryRouter><FloatingTop /></MemoryRouter>)
    expect(container.innerHTML).toBe("")
  })

  it("shows area name and admin link when area selected", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1", scenicAreas: [{ id: "a1", name: "灵山" }] })
    render(<MemoryRouter><FloatingTop /></MemoryRouter>)
    expect(screen.getByText("灵山")).toBeInTheDocument()
    expect(screen.getByRole("link")).toHaveAttribute("href", "/admin/login")
  })
})

describe("FloatingNav", () => {
  beforeEach(() => {
    useScenicAreaStore.setState({ scenicAreaId: null })
  })

  it("renders nothing when no scenic area selected", () => {
    const { container } = render(<MemoryRouter><FloatingNav /></MemoryRouter>)
    expect(container.innerHTML).toBe("")
  })

  it("renders nav buttons when area selected", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1" })
    render(<MemoryRouter><FloatingNav /></MemoryRouter>)
    expect(screen.getByText("💬 对话")).toBeInTheDocument()
    expect(screen.getByText("🗺️ 路线")).toBeInTheDocument()
  })

  it("highlights chat button on /chat", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1" })
    render(<MemoryRouter initialEntries={["/chat"]}><FloatingNav /></MemoryRouter>)
    const chatBtn = screen.getByText("💬 对话")
    expect(chatBtn.className).toContain("bg-primary")
  })

  it("highlights routes button on /routes", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1" })
    render(<MemoryRouter initialEntries={["/routes"]}><FloatingNav /></MemoryRouter>)
    const routesBtn = screen.getByText("🗺️ 路线")
    expect(routesBtn.className).toContain("bg-primary")
  })
})
