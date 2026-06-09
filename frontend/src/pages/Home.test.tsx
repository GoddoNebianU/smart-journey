import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { useScenicAreaStore } from "@/stores/scenicArea"

const mockGet = vi.fn()
vi.mock("@/lib/api", () => ({
  api: { get: mockGet },
}))

describe("Home", () => {
  beforeEach(async () => {
    mockGet.mockResolvedValue({ areas: [] })
    useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })
    const Home = (await import("./Home")).default
    render(<MemoryRouter><Home /></MemoryRouter>)
  })

  it("renders title", () => {
    expect(screen.getByText("智游天下")).toBeInTheDocument()
  })

  it("renders subtitle", () => {
    expect(screen.getByText("多模态数字人一站式智慧文旅系统")).toBeInTheDocument()
  })

  it("shows loading state when no areas", () => {
    expect(screen.getByText("正在加载景区列表...")).toBeInTheDocument()
  })

  it("renders admin link", () => {
    expect(screen.getByText("管理端")).toBeInTheDocument()
  })
})

describe("Home with areas", () => {
  beforeEach(async () => {
    mockGet.mockResolvedValue({
      areas: [{ id: "a1", name: "灵山", description: "佛教圣地", attraction_count: 10 }],
    })
    useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })
    const Home = (await import("./Home")).default
    render(<MemoryRouter><Home /></MemoryRouter>)
  })

  it("renders area cards", async () => {
    await waitFor(() => {
      expect(screen.getByText("灵山")).toBeInTheDocument()
    })
    expect(screen.getByText("佛教圣地")).toBeInTheDocument()
    expect(screen.getByText("10 个景点")).toBeInTheDocument()
  })
})
