import { describe, it, expect, beforeEach } from "vitest"
import { render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter } from "react-router-dom"
import { FloatingTop, FloatingNav } from "./FloatingBar"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { useChatStore } from "@/stores/chat"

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
})
