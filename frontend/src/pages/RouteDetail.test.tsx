import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Routes as RouterRoutes, Route } from "react-router-dom"
import { useScenicAreaStore } from "@/stores/scenicArea"
import RouteDetailPage from "./RouteDetail"

const { mockGet } = vi.hoisted(() => ({ mockGet: vi.fn() }))
vi.mock("@/lib/api", () => ({
  api: { get: mockGet },
}))

const mockRoute = {
  route_id: "r1",
  name: "历史文化游",
  tags: ["历史", "文化"],
  duration_hours: 4,
  description: "探寻历史足迹",
  match_score: 0.9,
  key_points: "大佛、寺庙",
  attractions: [
    {
      id: "a1",
      name: "灵山大佛",
      position: "山顶",
      highlights: "青铜巨佛",
      parameters: null,
      function: null,
      culture: null,
      description: null,
      show_info: null,
      remarks: null,
      tags: ["佛教"],
    },
    {
      id: "a2",
      name: "梵宫",
      position: "山脚",
      highlights: "佛教艺术",
      parameters: null,
      function: null,
      culture: null,
      description: null,
      show_info: null,
      remarks: null,
      tags: [],
    },
  ],
}

function renderDetailPage(routeId = "r1", withHistory = false) {
  const entries = withHistory ? ["/routes", `/routes/${routeId}`] : [`/routes/${routeId}`]
  return render(
    <MemoryRouter initialEntries={entries}>
      <RouterRoutes>
        <Route path="/routes" element={<div>routes list</div>} />
        <Route path="/routes/:id" element={<RouteDetailPage />} />
      </RouterRoutes>
    </MemoryRouter>
  )
}

describe("RouteDetail page", () => {
  beforeEach(() => {
    mockGet.mockReset()
    useScenicAreaStore.setState({
      scenicAreaId: "lingshan",
      scenicArea: { id: "lingshan", name: "灵山胜境", description: "", attraction_count: 0 },
      scenicAreas: [],
    })
  })

  it("shows loading state initially", () => {
    mockGet.mockReturnValue(new Promise(() => {}))
    renderDetailPage()
    expect(screen.getByText("加载中...")).toBeInTheDocument()
  })

  it("renders route name and description after load", async () => {
    mockGet.mockResolvedValue(mockRoute)
    renderDetailPage()

    await waitFor(() => {
      expect(screen.getByText("历史文化游")).toBeInTheDocument()
    })
    expect(screen.getByText("探寻历史足迹")).toBeInTheDocument()
    expect(screen.getByText(/预计游览时长：4小时/)).toBeInTheDocument()
  })

  it("renders attraction list", async () => {
    mockGet.mockResolvedValue(mockRoute)
    renderDetailPage()

    await waitFor(() => {
      expect(screen.getByText("包含景点")).toBeInTheDocument()
    })
    expect(screen.getByText("灵山大佛")).toBeInTheDocument()
    expect(screen.getByText("梵宫")).toBeInTheDocument()
    expect(screen.getByText("山顶")).toBeInTheDocument()
  })

  it("renders numbered markers for attractions", async () => {
    mockGet.mockResolvedValue(mockRoute)
    renderDetailPage()

    await waitFor(() => {
      expect(screen.getByText("灵山大佛")).toBeInTheDocument()
    })
    expect(screen.getByText("1")).toBeInTheDocument()
    expect(screen.getByText("2")).toBeInTheDocument()
  })

  it("shows not-found state when route is null after load", async () => {
    mockGet.mockRejectedValue(new Error("not found"))
    renderDetailPage()

    await waitFor(() => {
      expect(screen.getByText("路线未找到")).toBeInTheDocument()
    })
    expect(screen.getByText("返回路线列表")).toBeInTheDocument()
  })

  it("renders back button that navigates back", async () => {
    mockGet.mockResolvedValue(mockRoute)
    // withHistory=true 让 navigate(-1) 能回到 /routes
    renderDetailPage("r1", true)

    await waitFor(() => {
      expect(screen.getByText("历史文化游")).toBeInTheDocument()
    })

    await userEvent.click(screen.getByText("← 返回"))
    await waitFor(() => {
      expect(screen.getByText("routes list")).toBeInTheDocument()
    })
  })

  it("renders without attractions section when empty", async () => {
    mockGet.mockResolvedValue({ ...mockRoute, attractions: [] })
    renderDetailPage()

    await waitFor(() => {
      expect(screen.getByText("历史文化游")).toBeInTheDocument()
    })
    expect(screen.queryByText("包含景点")).not.toBeInTheDocument()
  })
})
