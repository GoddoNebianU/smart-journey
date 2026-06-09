import { render, screen, fireEvent } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { Header } from "./Header"
import { useScenicAreaStore } from "@/stores/scenicArea"

beforeEach(() => {
  useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })
})

describe("Header home variant", () => {
  it("shows the title 智游天下", () => {
    render(
      <MemoryRouter>
        <Header variant="home" />
      </MemoryRouter>
    )
    expect(screen.getByText("智游天下")).toBeInTheDocument()
  })

  it("has a link to 管理端", () => {
    render(
      <MemoryRouter>
        <Header variant="home" />
      </MemoryRouter>
    )
    const link = screen.getByText("管理端")
    expect(link).toBeInTheDocument()
    expect(link.closest("a")).toHaveAttribute("href", "/admin/login")
  })
})

describe("Header tourist variant", () => {
  it("shows the title 智游天下", () => {
    render(
      <MemoryRouter>
        <Header variant="tourist" />
      </MemoryRouter>
    )
    expect(screen.getByText("智游天下")).toBeInTheDocument()
  })

  it("shows the current scenic area name", () => {
    useScenicAreaStore.setState({
      scenicAreaId: "test-id",
      scenicAreas: [{ id: "test-id", name: "黄山", description: "", attraction_count: 0 }],
    })
    render(
      <MemoryRouter>
        <Header variant="tourist" />
      </MemoryRouter>
    )
    expect(screen.getByText(/当前：黄山/)).toBeInTheDocument()
  })

  it("shows the 退出景区 button", () => {
    render(
      <MemoryRouter>
        <Header variant="tourist" />
      </MemoryRouter>
    )
    expect(screen.getByText("退出景区")).toBeInTheDocument()
  })

  it("clears scenicAreaId on 退出景区 click", () => {
    useScenicAreaStore.setState({
      scenicAreaId: "test-id",
      scenicAreas: [{ id: "test-id", name: "黄山", description: "", attraction_count: 0 }],
    })
    render(
      <MemoryRouter>
        <Header variant="tourist" />
      </MemoryRouter>
    )
    fireEvent.click(screen.getByText("退出景区"))
    expect(useScenicAreaStore.getState().scenicAreaId).toBeNull()
  })

  it("has a link to 管理端", () => {
    render(
      <MemoryRouter>
        <Header variant="tourist" />
      </MemoryRouter>
    )
    const link = screen.getByText("管理端")
    expect(link).toBeInTheDocument()
    expect(link.closest("a")).toHaveAttribute("href", "/admin/login")
  })
})
