import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor, fireEvent } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { useAdminStore } from "@/stores/admin"
import type {
  SentimentTrendItem,
  KeywordItem,
} from "@/types"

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
import Reports from "./Reports"

const sentimentTrend: SentimentTrendItem[] = [
  { date: "2025-06-12", positive: 70, neutral: 20, negative: 10 },
  { date: "2025-06-13", positive: 80, neutral: 15, negative: 5 },
]
const keywords: KeywordItem[] = [
  { word: "美丽", count: 12 },
  { word: "推荐", count: 8 },
]

function setupGet(
  trend: SentimentTrendItem[] = sentimentTrend,
  kws: KeywordItem[] = keywords,
) {
  vi.mocked(api.get).mockImplementation((url: string) => {
    if (url.startsWith("/admin/reports/sentiment")) {
      return Promise.resolve({ trend })
    }
    if (url.startsWith("/admin/reports/keywords")) {
      return Promise.resolve({ keywords: kws })
    }
    return Promise.resolve({})
  })
}

describe("Reports", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    useAdminStore.setState({
      apiKey: "test-key",
      isAuthenticated: true,
      scenicAreaId: "lingshan",
      scenicAreas: [{ id: "lingshan", name: "灵山胜境" }],
    })
  })

  it("renders report title and card titles", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <Reports />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("数据报告")).toBeInTheDocument())
    expect(screen.getByText("情感分析")).toBeInTheDocument()
    expect(screen.getByText("热门关键词")).toBeInTheDocument()
    expect(screen.getByText("AI 建议")).toBeInTheDocument()
  })

  it("renders keywords from the api response", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <Reports />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("美丽")).toBeInTheDocument())
    expect(screen.getByText("推荐")).toBeInTheDocument()
  })

  it("renders the generate report button", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <Reports />
      </MemoryRouter>,
    )
    await waitFor(() =>
      expect(
        screen.getByRole("button", { name: "生成报告" }),
      ).toBeInTheDocument(),
    )
  })

  it("calls the generate api with a date range when clicked", async () => {
    setupGet()
    vi.mocked(api.post).mockResolvedValueOnce({ report: "建议内容" })
    render(
      <MemoryRouter>
        <Reports />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("美丽")).toBeInTheDocument())

    fireEvent.click(screen.getByRole("button", { name: "生成报告" }))

    await waitFor(() =>
      expect(vi.mocked(api.post)).toHaveBeenCalledWith(
        "/admin/reports/generate",
        expect.objectContaining({
          start_date: expect.any(String),
          end_date: expect.any(String),
        }),
      ),
    )
  })

  it("shows an error alert when generate fails", async () => {
    setupGet()
    vi.mocked(api.post).mockRejectedValueOnce(new Error("unavailable"))
    render(
      <MemoryRouter>
        <Reports />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("美丽")).toBeInTheDocument())

    fireEvent.click(screen.getByRole("button", { name: "生成报告" }))

    await waitFor(() =>
      expect(
        screen.getByText("报告生成失败，请稍后重试"),
      ).toBeInTheDocument(),
    )
  })

  it("renders the generated report content on success", async () => {
    setupGet()
    vi.mocked(api.post).mockResolvedValueOnce({
      report: "根据近期情感数据，建议加强周末导览服务。",
    })
    render(
      <MemoryRouter>
        <Reports />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("美丽")).toBeInTheDocument())

    fireEvent.click(screen.getByRole("button", { name: "生成报告" }))

    await waitFor(() =>
      expect(
        screen.getByText("根据近期情感数据，建议加强周末导览服务。"),
      ).toBeInTheDocument(),
    )
  })

  it("renders empty placeholders when api returns no data", async () => {
    setupGet([], [])
    render(
      <MemoryRouter>
        <Reports />
      </MemoryRouter>,
    )
    await waitFor(() =>
      expect(screen.getByText("暂无情感数据")).toBeInTheDocument(),
    )
    expect(screen.getByText("暂无数据")).toBeInTheDocument()
  })

  it("shows a loading spinner initially", () => {
    vi.mocked(api.get).mockReturnValue(new Promise(() => {}))
    const { container } = render(
      <MemoryRouter>
        <Reports />
      </MemoryRouter>,
    )
    expect(container.querySelector(".ant-spin")).toBeInTheDocument()
  })
})
