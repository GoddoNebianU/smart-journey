import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor, fireEvent } from "@testing-library/react"
import { MemoryRouter, useLocation } from "react-router-dom"
import { useScenicAreaStore } from "@/stores/scenicArea"

const { mockGet, handleApiError } = vi.hoisted(() => ({
  mockGet: vi.fn(),
  handleApiError: vi.fn(),
}))

vi.mock("@/lib/api", () => ({
  api: { get: mockGet },
}))

vi.mock("@/lib/error", () => ({
  handleApiError,
}))

import Home from "./Home"

function LocationProbe() {
  const location = useLocation()
  return <div data-testid="location">{location.pathname}</div>
}

describe("Home", () => {
  beforeEach(() => {
    mockGet.mockResolvedValue({ areas: [] })
    useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })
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
  beforeEach(() => {
    mockGet.mockResolvedValue({
      areas: [{ id: "a1", name: "灵山", description: "佛教圣地", attraction_count: 10 }],
    })
    useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })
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

describe("Home error handling", () => {
  beforeEach(() => {
    handleApiError.mockReset()
    useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })
  })

  it("invokes handleApiError when the api rejects", async () => {
    const err = new Error("network down")
    mockGet.mockRejectedValueOnce(err)

    render(<MemoryRouter><Home /></MemoryRouter>)

    await waitFor(() => {
      expect(handleApiError).toHaveBeenCalledWith(err, "加载景区列表失败")
    })
  })
})

describe("Home interactions", () => {
  it("selects an area and navigates to /chat when its card is clicked", async () => {
    mockGet.mockResolvedValueOnce({
      areas: [{ id: "a1", name: "灵山", description: "佛教圣地", attraction_count: 10 }],
    })
    useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })

    render(
      <MemoryRouter>
        <Home />
        <LocationProbe />
      </MemoryRouter>,
    )

    const card = await screen.findByText("灵山")
    fireEvent.click(card)

    expect(useScenicAreaStore.getState().scenicAreaId).toBe("a1")
    await waitFor(() => {
      expect(screen.getByTestId("location")).toHaveTextContent("/chat")
    })
  })
})
