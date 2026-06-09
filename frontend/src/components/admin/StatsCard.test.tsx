import { render, screen } from "@testing-library/react"
import { StatsCard } from "./StatsCard"

describe("StatsCard", () => {
  it("renders the label", () => {
    render(<StatsCard label="用户数" value={42} />)
    expect(screen.getByText("用户数")).toBeInTheDocument()
  })

  it("renders the value", () => {
    render(<StatsCard label="用户数" value={42} />)
    expect(screen.getByText("42")).toBeInTheDocument()
  })

  it("renders the icon when provided", () => {
    render(<StatsCard label="用户数" value={42} icon={<span data-testid="test-icon">🔥</span>} />)
    expect(screen.getByTestId("test-icon")).toBeInTheDocument()
  })
})
