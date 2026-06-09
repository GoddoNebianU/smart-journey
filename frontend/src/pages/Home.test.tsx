import { render, screen, waitFor } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import Home from "./Home"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { api } from "@/lib/api"

vi.mock("@/lib/api", () => ({
  api: { get: vi.fn() },
}))

const mockAreas = [
  { id: "1", name: "黄山", description: "五岳归来不看山，黄山归来不看岳", attraction_count: 10 },
  { id: "2", name: "西湖", description: "欲把西湖比西子，淡妆浓抹总相宜", attraction_count: 8 },
]

beforeEach(() => {
  useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })
  vi.mocked(api.get).mockResolvedValue({ areas: mockAreas })
})

describe("Home page", () => {
  it("renders the title 智游天下", () => {
    render(
      <MemoryRouter>
        <Home />
      </MemoryRouter>
    )
    expect(screen.getByText("智游天下")).toBeInTheDocument()
  })

  it("renders the subtitle", () => {
    render(
      <MemoryRouter>
        <Home />
      </MemoryRouter>
    )
    expect(screen.getByText("多模态数字人一站式智慧文旅系统")).toBeInTheDocument()
  })

  it("shows loading text when no areas", () => {
    vi.mocked(api.get).mockResolvedValue({ areas: [] })
    render(
      <MemoryRouter>
        <Home />
      </MemoryRouter>
    )
    expect(screen.getByText("正在加载景区列表...")).toBeInTheDocument()
  })

  it("renders area cards with names after loading", async () => {
    render(
      <MemoryRouter>
        <Home />
      </MemoryRouter>
    )
    await waitFor(() => {
      expect(screen.getByText("黄山")).toBeInTheDocument()
    })
    expect(screen.getByText("西湖")).toBeInTheDocument()
  })
})
