import { render, screen } from "@testing-library/react"
import { vi, describe, it, expect } from "vitest"
import { KeywordCloud } from "./KeywordCloud"

// Mock antd Tag
vi.mock("antd", () => ({
  Tag: ({ children, color, title }: any) => (
    <span data-testid="keyword-tag" data-color={color} title={title}>
      {children}
    </span>
  ),
}))

describe("KeywordCloud", () => {
  it("renders '暂无数据' when keywords is empty array", () => {
    render(<KeywordCloud keywords={[]} />)
    expect(screen.getByText("暂无数据")).toBeInTheDocument()
  })

  it("renders '暂无数据' when keywords is undefined", () => {
    render(<KeywordCloud />)
    expect(screen.getByText("暂无数据")).toBeInTheDocument()
  })

  it("renders tag for each keyword when data provided", () => {
    const keywords = [
      { word: "美丽", count: 10 },
      { word: "风景", count: 8 },
      { word: "推荐", count: 5 },
    ]
    render(<KeywordCloud keywords={keywords} />)
    expect(screen.getAllByTestId("keyword-tag")).toHaveLength(3)
    expect(screen.getByText("美丽")).toBeInTheDocument()
    expect(screen.getByText("风景")).toBeInTheDocument()
    expect(screen.getByText("推荐")).toBeInTheDocument()
  })

  it("assigns color based on count ratio", () => {
    const keywords = [
      { word: "美丽", count: 10 },
      { word: "风景", count: 6 },
      { word: "推荐", count: 2 },
    ]
    render(<KeywordCloud keywords={keywords} />)

    const tags = screen.getAllByTestId("keyword-tag")
    expect(tags[0]).toHaveAttribute("data-color", "red")
    expect(tags[0]).toHaveAttribute("title", "美丽: 10次")
    expect(tags[1]).toHaveAttribute("data-color", "blue")
    expect(tags[1]).toHaveAttribute("title", "风景: 6次")
    expect(tags[2]).toHaveAttribute("data-color", "default")
    expect(tags[2]).toHaveAttribute("title", "推荐: 2次")
  })
})
