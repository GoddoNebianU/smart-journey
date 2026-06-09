import { render, screen } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { Sidebar } from "./Sidebar"

describe("Sidebar", () => {
  it("renders nav item 对话", () => {
    render(
      <MemoryRouter>
        <Sidebar />
      </MemoryRouter>
    )
    expect(screen.getByText("对话")).toBeInTheDocument()
  })

  it("renders nav item 路线推荐", () => {
    render(
      <MemoryRouter>
        <Sidebar />
      </MemoryRouter>
    )
    expect(screen.getByText("路线推荐")).toBeInTheDocument()
  })

  it("links to /chat", () => {
    render(
      <MemoryRouter>
        <Sidebar />
      </MemoryRouter>
    )
    const link = screen.getByText("对话").closest("a")
    expect(link).toHaveAttribute("href", "/chat")
  })

  it("links to /routes", () => {
    render(
      <MemoryRouter>
        <Sidebar />
      </MemoryRouter>
    )
    const link = screen.getByText("路线推荐").closest("a")
    expect(link).toHaveAttribute("href", "/routes")
  })
})
