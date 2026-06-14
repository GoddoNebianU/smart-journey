import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Routes as RouterRoutes, Route } from "react-router-dom"
import { useScenicAreaStore } from "@/stores/scenicArea"
import RoutesPage from "./Routes"

const { mockGet } = vi.hoisted(() => ({ mockGet: vi.fn() }))
vi.mock("@/lib/api", () => ({
  api: { get: mockGet },
}))

const mockRoutes = [
  {
    route_id: "r1",
    name: "历史文化游",
    tags: ["历史", "文化"],
    duration_hours: 4,
    description: "探寻历史足迹",
    match_score: 0.9,
    attractions: [],
  },
  {
    route_id: "r2",
    name: "自然风光线",
    tags: ["自然"],
    duration_hours: 6,
    description: "欣赏自然美景",
    attractions: [],
  },
]

function renderPage(initialPath = "/routes") {
  return render(
    <MemoryRouter initialEntries={[initialPath]}>
      <RouterRoutes>
        <Route path="/routes" element={<RoutesPage />} />
        <Route path="/routes/:id" element={<div>detail page</div>} />
      </RouterRoutes>
    </MemoryRouter>
  )
}

// 筛选条标签（可点击）在路线卡片标签之前渲染，取 [0] 即筛选条的 chip
function getChip(text: string) {
  return screen.getAllByText(text)[0]
}

describe("Routes page", () => {
  beforeEach(() => {
    mockGet.mockReset()
    useScenicAreaStore.setState({
      scenicAreaId: "lingshan",
      scenicArea: { id: "lingshan", name: "灵山胜境", description: "", attraction_count: 0 },
      scenicAreas: [],
    })
  })

  it("renders page title", async () => {
    mockGet.mockResolvedValue({ routes: [] })
    renderPage()
    expect(screen.getByText("游览路线")).toBeInTheDocument()
  })

  it("renders route cards after loading", async () => {
    mockGet.mockResolvedValue({ routes: mockRoutes })
    renderPage()

    await waitFor(() => {
      expect(screen.getByText("历史文化游")).toBeInTheDocument()
    })
    expect(screen.getByText("自然风光线")).toBeInTheDocument()
    expect(screen.getByText("探寻历史足迹")).toBeInTheDocument()
    expect(screen.getByText("4 小时")).toBeInTheDocument()
    expect(screen.getByText("6 小时")).toBeInTheDocument()
  })

  it("renders filter chips for unique tags", async () => {
    mockGet.mockResolvedValue({ routes: mockRoutes })
    renderPage()

    await waitFor(() => {
      expect(getChip("历史")).toBeInTheDocument()
    })
    expect(getChip("文化")).toBeInTheDocument()
    expect(getChip("自然")).toBeInTheDocument()
  })

  it("filters routes by selected tag", async () => {
    mockGet.mockResolvedValue({ routes: mockRoutes })
    renderPage()

    await waitFor(() => {
      expect(screen.getByText("历史文化游")).toBeInTheDocument()
    })

    await userEvent.click(getChip("自然"))

    expect(screen.getByText("自然风光线")).toBeInTheDocument()
    expect(screen.queryByText("历史文化游")).not.toBeInTheDocument()
  })

  it("clears filter when clear button clicked", async () => {
    mockGet.mockResolvedValue({ routes: mockRoutes })
    renderPage()

    await waitFor(() => {
      expect(screen.getByText("历史文化游")).toBeInTheDocument()
    })

    await userEvent.click(getChip("自然"))
    expect(screen.queryByText("历史文化游")).not.toBeInTheDocument()

    await userEvent.click(screen.getByText("清除筛选"))
    expect(screen.getByText("历史文化游")).toBeInTheDocument()
    expect(screen.getByText("自然风光线")).toBeInTheDocument()
  })

  it("navigates to detail on card click", async () => {
    mockGet.mockResolvedValue({ routes: mockRoutes })
    renderPage()

    await waitFor(() => {
      expect(screen.getByText("历史文化游")).toBeInTheDocument()
    })

    await userEvent.click(screen.getByText("历史文化游"))
    await waitFor(() => {
      expect(screen.getByText("detail page")).toBeInTheDocument()
    })
  })

  it("shows empty message when no routes match", async () => {
    mockGet.mockResolvedValue({ routes: [] })
    renderPage()

    await waitFor(() => {
      expect(screen.getByText("没有匹配的路线")).toBeInTheDocument()
    })
  })
})
