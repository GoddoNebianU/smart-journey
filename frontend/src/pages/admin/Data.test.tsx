import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor, fireEvent } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { useAdminStore } from "@/stores/admin"
import type { Attraction, RouteAdminItem } from "@/types"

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
import Data from "./Data"

const attractions: Attraction[] = [
  {
    id: "a1",
    name: "大佛",
    position: "景区中心",
    parameters: null,
    function: null,
    culture: null,
    description: "标志性景点",
    highlights: null,
    show_info: null,
    remarks: null,
    tags: ["佛教", "经典"],
    sort_order: 1,
    is_active: true,
  },
]
const routes: RouteAdminItem[] = [
  {
    id: "r1",
    name: "精华路线",
    tags: ["经典"],
    duration_hours: 3,
    description: null,
    key_points: null,
    attraction_ids: ["a1"],
    sort_order: 1,
    is_active: true,
  },
]

function setupGet(
  attractionsData: Attraction[] = attractions,
  routesData: RouteAdminItem[] = routes,
) {
  vi.mocked(api.get).mockImplementation((url: string) => {
    if (url.startsWith("/admin/attractions")) {
      return Promise.resolve({ attractions: attractionsData })
    }
    if (url.startsWith("/admin/routes")) {
      return Promise.resolve({ routes: routesData })
    }
    return Promise.resolve({})
  })
}

describe("Data", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    useAdminStore.setState({
      apiKey: "test-key",
      isAuthenticated: true,
      scenicAreaId: "lingshan",
      scenicAreas: [{ id: "lingshan", name: "灵山胜境" }],
    })
  })

  it("renders page title, tabs and action buttons", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <Data />
      </MemoryRouter>,
    )
    expect(screen.getByText("数据管理")).toBeInTheDocument()
    expect(screen.getByText("景点管理")).toBeInTheDocument()
    expect(screen.getByText("路线管理")).toBeInTheDocument()
    expect(screen.getByText("新增景点")).toBeInTheDocument()
    expect(screen.getByText(/导入景点/)).toBeInTheDocument()
  })

  it("loads and renders the attractions table", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <Data />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("大佛")).toBeInTheDocument())
    expect(screen.getByText("佛教")).toBeInTheDocument()
    expect(screen.getByText("经典")).toBeInTheDocument()
  })

  it("switches to routes tab and renders route rows", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <Data />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("大佛")).toBeInTheDocument())

    fireEvent.click(screen.getByText("路线管理"))
    await waitFor(() => expect(screen.getByText("精华路线")).toBeInTheDocument())
    expect(screen.getByText("3h")).toBeInTheDocument()
    // attractions table now hidden
    expect(screen.queryByText("大佛")).not.toBeInTheDocument()
  })

  it("renders edit and delete action buttons for each row", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <Data />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("大佛")).toBeInTheDocument())
    expect(screen.getAllByText("编辑")).toHaveLength(1)
    expect(screen.getAllByText("删除")).toHaveLength(1)
  })

  it("creates a new attraction via the modal form", async () => {
    setupGet()
    vi.mocked(api.post).mockResolvedValueOnce({ id: "new1", name: "新景点" })
    render(
      <MemoryRouter>
        <Data />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("大佛")).toBeInTheDocument())

    fireEvent.click(screen.getByText("新增景点"))

    const idInput = await screen.findByRole("textbox", { name: /ID/ })
    const nameInput = await screen.findByRole("textbox", { name: /名称/ })
    fireEvent.change(idInput, { target: { value: "new1" } })
    fireEvent.change(nameInput, { target: { value: "新景点" } })
    fireEvent.click(screen.getByRole("button", { name: /^ok$/i }))

    await waitFor(() =>
      expect(vi.mocked(api.post)).toHaveBeenCalledWith(
        "/admin/attractions",
        expect.objectContaining({ id: "new1", name: "新景点" }),
      ),
    )
    await waitFor(() =>
      expect(screen.getByText("保存成功")).toBeInTheDocument(),
    )
  })

  it("edits an existing attraction via the modal form", async () => {
    setupGet()
    vi.mocked(api.put).mockResolvedValueOnce({ status: "ok" })
    render(
      <MemoryRouter>
        <Data />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("大佛")).toBeInTheDocument())

    fireEvent.click(screen.getByText("编辑"))
    await screen.findByRole("textbox", { name: /名称/ })
    fireEvent.click(screen.getByRole("button", { name: /^ok$/i }))

    await waitFor(() =>
      expect(vi.mocked(api.put)).toHaveBeenCalledWith(
        "/admin/attractions/a1",
        expect.objectContaining({ id: "a1", name: "大佛" }),
      ),
    )
    await waitFor(() =>
      expect(screen.getByText("保存成功")).toBeInTheDocument(),
    )
  })

  it("deletes an attraction and removes it from the table", async () => {
    setupGet()
    vi.mocked(api.delete).mockResolvedValueOnce({ status: "ok" })
    render(
      <MemoryRouter>
        <Data />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("大佛")).toBeInTheDocument())

    fireEvent.click(screen.getByText("删除"))

    await waitFor(() =>
      expect(vi.mocked(api.delete)).toHaveBeenCalledWith(
        "/admin/attractions/a1",
      ),
    )
    await waitFor(() =>
      expect(screen.getByText("删除成功")).toBeInTheDocument(),
    )
    await waitFor(() =>
      expect(screen.queryByText("大佛")).not.toBeInTheDocument(),
    )
  })

  it("imports attractions from a json file", async () => {
    setupGet()
    vi.mocked(api.post).mockResolvedValueOnce({ created: 1, skipped: 0 })
    const { container } = render(
      <MemoryRouter>
        <Data />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("大佛")).toBeInTheDocument())

    const fileInput = container.querySelector(
      "#data-import",
    ) as HTMLInputElement
    expect(fileInput).not.toBeNull()
    const file = new File([JSON.stringify(attractions)], "data.json", {
      type: "application/json",
    })
    await fireEvent.change(fileInput, { target: { files: [file] } })

    await waitFor(() =>
      expect(vi.mocked(api.post)).toHaveBeenCalledWith(
        "/admin/attractions/import",
        expect.any(Array),
      ),
    )
    await waitFor(() =>
      expect(screen.getByText("导入成功")).toBeInTheDocument(),
    )
  })

  it("renders empty tables without crashing when no data", async () => {
    setupGet([], [])
    render(
      <MemoryRouter>
        <Data />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("数据管理")).toBeInTheDocument())
    expect(screen.queryByText("大佛")).not.toBeInTheDocument()
    fireEvent.click(screen.getByText("路线管理"))
    await waitFor(() => expect(screen.queryByText("精华路线")).not.toBeInTheDocument())
  })
})
