import { describe, it, expect, beforeEach } from "vitest"
import { render, screen, fireEvent } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, useLocation } from "react-router-dom"
import { FloatingTop, FloatingNav } from "./FloatingBar"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { useChatStore } from "@/stores/chat"

function LocationProbe() {
  const location = useLocation()
  return <div data-testid="location">{location.pathname}</div>
}

function renderWithRouter(children: React.ReactNode, initialPath = "/") {
  return render(
    <MemoryRouter initialEntries={[initialPath]}>
      {children}
      <LocationProbe />
    </MemoryRouter>,
  )
}

describe("FloatingTop", () => {
  beforeEach(() => {
    useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })
  })

  it("renders nothing when no scenic area selected", () => {
    const { container } = render(<MemoryRouter><FloatingTop /></MemoryRouter>)
    expect(container.innerHTML).toBe("")
  })

  it("does not render (merged into FloatingNav)", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1", scenicAreas: [{ id: "a1", name: "灵山", description: "", attraction_count: 0 }] })
    const { container } = render(<MemoryRouter><FloatingTop /></MemoryRouter>)
    expect(container.innerHTML).toBe("")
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
    expect(screen.getByText("对话")).toBeInTheDocument()
    expect(screen.getByText("路线")).toBeInTheDocument()
  })

  it("shows area name and admin link (merged from FloatingTop)", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1", scenicAreas: [{ id: "a1", name: "灵山", description: "", attraction_count: 0 }] })
    render(<MemoryRouter><FloatingNav /></MemoryRouter>)
    expect(screen.getByText("灵山")).toBeInTheDocument()
    expect(screen.getByRole("link")).toHaveAttribute("href", "/admin/login")
  })

  it("highlights chat button on /chat", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1" })
    render(<MemoryRouter initialEntries={["/chat"]}><FloatingNav /></MemoryRouter>)
    const chatBtn = screen.getByText("对话")
    expect(chatBtn.className).toContain("bg-primary")
  })

  it("highlights routes button on /routes", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1" })
    render(<MemoryRouter initialEntries={["/routes"]}><FloatingNav /></MemoryRouter>)
    const routesBtn = screen.getByText("路线")
    expect(routesBtn.className).toContain("bg-primary")
  })

  it("shows immersion toggle on /chat and toggles showHuman", async () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1", scenicAreas: [{ id: "a1", name: "灵山", description: "", attraction_count: 0 }] })
    useChatStore.setState({ showHuman: false })
    render(<MemoryRouter initialEntries={["/chat"]}><FloatingNav /></MemoryRouter>)

    expect(screen.getByText("沉浸模式")).toBeInTheDocument()

    await userEvent.click(screen.getByText("沉浸模式"))
    expect(useChatStore.getState().showHuman).toBe(true)
    expect(screen.getByText("显示聊天")).toBeInTheDocument()
  })

  it("navigates to /chat when clicking the chat button", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1" })
    renderWithRouter(<FloatingNav />, "/routes")
    fireEvent.click(screen.getByText("对话"))
    expect(screen.getByTestId("location")).toHaveTextContent("/chat")
  })

  it("navigates to /routes when clicking the routes button", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1" })
    renderWithRouter(<FloatingNav />, "/chat")
    fireEvent.click(screen.getByText("路线"))
    expect(screen.getByTestId("location")).toHaveTextContent("/routes")
  })

  it("clears scenic area and navigates home when clicking exit", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1", scenicAreas: [{ id: "a1", name: "灵山", description: "", attraction_count: 0 }] })
    renderWithRouter(<FloatingNav />, "/chat")
    fireEvent.click(screen.getByText("退出"))
    expect(useScenicAreaStore.getState().scenicAreaId).toBeNull()
    expect(screen.getByTestId("location")).toHaveTextContent("/")
  })

  it("hides immersion toggle container on /routes via collapsed width", () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1", scenicAreas: [{ id: "a1", name: "灵山", description: "", attraction_count: 0 }] })
    useChatStore.setState({ showHuman: false })
    const { container } = render(<MemoryRouter initialEntries={["/routes"]}><FloatingNav /></MemoryRouter>)
    const collapsed = container.querySelector(".max-w-0.opacity-0")
    expect(collapsed).toBeInTheDocument()
  })

  it("toggles showHuman back to false when already true", async () => {
    useScenicAreaStore.setState({ scenicAreaId: "a1", scenicAreas: [{ id: "a1", name: "灵山", description: "", attraction_count: 0 }] })
    useChatStore.setState({ showHuman: true })
    render(<MemoryRouter initialEntries={["/chat"]}><FloatingNav /></MemoryRouter>)

    expect(screen.getByText("显示聊天")).toBeInTheDocument()

    await userEvent.click(screen.getByText("显示聊天"))
    expect(useChatStore.getState().showHuman).toBe(false)
    expect(screen.getByText("沉浸模式")).toBeInTheDocument()
  })

  it("renders without current area name when scenicAreaId not in scenicAreas", () => {
    useScenicAreaStore.setState({ scenicAreaId: "unknown", scenicAreas: [{ id: "a1", name: "灵山", description: "", attraction_count: 0 }] })
    render(<MemoryRouter><FloatingNav /></MemoryRouter>)
    expect(screen.queryByText("灵山")).not.toBeInTheDocument()
    expect(screen.getByText("对话")).toBeInTheDocument()
  })
})
