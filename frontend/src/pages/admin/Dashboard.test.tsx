import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { useAdminStore } from "@/stores/admin"
import type { SentimentTrendItem } from "@/types"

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

const sentimentTrend: SentimentTrendItem[] = [
  { date: "2025-06-12", positive: 70, neutral: 20, negative: 10 },
]

function setupGet(
  dashboard: unknown = dashboardData,
  sentiment: SentimentTrendItem[] | null = sentimentTrend,
) {
  vi.mocked(api.get).mockImplementation((url: string) => {
    if (url.startsWith("/admin/dashboard")) {
      return Promise.resolve(dashboard)
    }
    if (url.startsWith("/admin/reports/sentiment")) {
      return sentiment === null
        ? Promise.reject(new Error("network error"))
        : Promise.resolve({ trend: sentiment })
    }
    return Promise.resolve({})
  })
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
    setupGet()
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
    setupGet()
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("85%")).toBeInTheDocument())
  })

  it("renders the trend chart and hot topics sections", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    await waitFor(() =>
      expect(screen.getAllByText("情感趋势").length).toBeGreaterThan(0),
    )
    expect(screen.getByText("热门话题")).toBeInTheDocument()
    expect(screen.queryByText("暂无情感数据")).not.toBeInTheDocument()
  })

  it("renders sentiment placeholder when trend is empty", async () => {
    setupGet(dashboardData, [])
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    await waitFor(() =>
      expect(screen.getByText("暂无情感数据")).toBeInTheDocument(),
    )
  })

  it("keeps dashboard working even if sentiment API fails", async () => {
    setupGet(dashboardData, null)
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("管理面板")).toBeInTheDocument())
    expect(screen.getByText("暂无情感数据")).toBeInTheDocument()
  })

  it("renders the top keywords in the keyword cloud", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("美丽")).toBeInTheDocument())
    expect(screen.getByText("风景")).toBeInTheDocument()
  })

  it("renders empty values when all metrics are zero", async () => {
    setupGet(
      {
        today: {
          sessions: 0,
          online_visitors: 0,
          satisfaction: 0,
          top_keywords: [],
        },
        trend: [],
      },
      [],
    )
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("今日会话")).toBeInTheDocument())
    expect(screen.getByText("0%")).toBeInTheDocument()
    expect(screen.getByText("暂无数据")).toBeInTheDocument()
  })

  it("keeps the spinner visible when the api call fails", async () => {
    vi.mocked(api.get).mockRejectedValue(new Error("network error"))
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
