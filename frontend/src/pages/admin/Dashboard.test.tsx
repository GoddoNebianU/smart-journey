import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { useAdminStore } from "@/stores/admin"

vi.mock("@/lib/api", () => ({
  api: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
    upload: vi.fn(),
  },
}))

import { api } from "@/lib/api"
import Dashboard from "./Dashboard"

const dashboardData = {
  today: {
    sessions: 12,
    online_visitors: 5,
    satisfaction: 0.846,
    top_keywords: [
      { word: "美丽", count: 10 },
      { word: "风景", count: 6 },
    ],
  },
  trend: [{ date: "2025-06-13", satisfaction: 0.8, sessions: 10 }],
}

describe("Dashboard", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    useAdminStore.setState({
      apiKey: "test-key",
      isAuthenticated: true,
      scenicAreaId: "lingshan",
      scenicAreas: [{ id: "lingshan", name: "灵山胜境" }],
    })
  })

  it("shows a loading spinner while data is being fetched", () => {
    vi.mocked(api.get).mockReturnValue(new Promise(() => {}))
    const { container } = render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    expect(container.querySelector(".ant-spin")).toBeInTheDocument()
  })

  it("renders stat cards with today's metrics after data loads", async () => {
    vi.mocked(api.get).mockResolvedValueOnce(dashboardData)
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )

    await waitFor(() => expect(screen.getByText("管理面板")).toBeInTheDocument())
    expect(screen.getByText("今日会话")).toBeInTheDocument()
    expect(screen.getByText("在线访客")).toBeInTheDocument()
    expect(screen.getByText("满意度")).toBeInTheDocument()
    expect(screen.getByText("热词数")).toBeInTheDocument()
  })

  it("renders the satisfaction value rounded to a percentage", async () => {
    vi.mocked(api.get).mockResolvedValueOnce(dashboardData)
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("85%")).toBeInTheDocument())
  })

  it("renders the trend chart and hot topics sections", async () => {
    vi.mocked(api.get).mockResolvedValueOnce(dashboardData)
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("情感趋势")).toBeInTheDocument())
    expect(screen.getByText("热门话题")).toBeInTheDocument()
    // Dashboard passes no props to SentimentChart -> empty placeholder
    expect(screen.getByText("暂无情感数据")).toBeInTheDocument()
  })

  it("renders the top keywords in the keyword cloud", async () => {
    vi.mocked(api.get).mockResolvedValueOnce(dashboardData)
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("美丽")).toBeInTheDocument())
    expect(screen.getByText("风景")).toBeInTheDocument()
  })

  it("renders empty values when all metrics are zero", async () => {
    vi.mocked(api.get).mockResolvedValueOnce({
      today: {
        sessions: 0,
        online_visitors: 0,
        satisfaction: 0,
        top_keywords: [],
      },
      trend: [],
    })
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("今日会话")).toBeInTheDocument())
    expect(screen.getByText("0%")).toBeInTheDocument()
    // KeywordCloud shows this placeholder for an empty keyword list
    expect(screen.getByText("暂无数据")).toBeInTheDocument()
  })

  it("keeps the spinner visible when the api call fails", async () => {
    vi.mocked(api.get).mockRejectedValueOnce(new Error("network error"))
    const { container } = render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    await waitFor(() => {
      expect(container.querySelector(".ant-spin")).toBeInTheDocument()
    })
  })
})
