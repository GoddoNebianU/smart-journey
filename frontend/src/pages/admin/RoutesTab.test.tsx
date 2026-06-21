import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor, fireEvent } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { useAdminStore } from "@/stores/admin"
import type { RouteAdminItem } from "@/types"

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
import { RoutesTab } from "./RoutesTab"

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

function setupGet(routesData: RouteAdminItem[] = routes) {
  vi.mocked(api.get).mockImplementation((url: string) => {
    if (url.startsWith("/admin/routes")) {
      return Promise.resolve({ routes: routesData })
    }
    return Promise.resolve({})
  })
}

describe("RoutesTab", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    useAdminStore.setState({
      apiKey: "test-key",
      isAuthenticated: true,
      scenicAreaId: "lingshan",
      scenicAreas: [{ id: "lingshan", name: "灵山胜境" }],
    })
  })

  it("renders toolbar buttons", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <RoutesTab />
      </MemoryRouter>,
    )
    expect(screen.getByText("导入路线")).toBeInTheDocument()
    expect(screen.getByText("新增路线")).toBeInTheDocument()
  })

  it("loads and renders route rows", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <RoutesTab />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("精华路线")).toBeInTheDocument())
    expect(screen.getByText("经典")).toBeInTheDocument()
    expect(screen.getByText("3h")).toBeInTheDocument()
  })

  it("renders edit and delete action buttons for each row", async () => {
    setupGet()
    render(
      <MemoryRouter>
        <RoutesTab />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("精华路线")).toBeInTheDocument())
    expect(screen.getAllByText("编辑")).toHaveLength(1)
    expect(screen.getAllByText("删除")).toHaveLength(1)
  })

  it("creates a new route via the modal form", async () => {
    setupGet()
    vi.mocked(api.post).mockResolvedValueOnce({ id: "new1", name: "新路线" })
    render(
      <MemoryRouter>
        <RoutesTab />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("精华路线")).toBeInTheDocument())

    fireEvent.click(screen.getByText("新增路线"))

    const idInput = await screen.findByRole("textbox", { name: /ID/ })
    const nameInput = await screen.findByRole("textbox", { name: /名称/ })
    fireEvent.change(idInput, { target: { value: "new1" } })
    fireEvent.change(nameInput, { target: { value: "新路线" } })
    fireEvent.click(screen.getByRole("button", { name: /^ok$/i }))

    await waitFor(() =>
      expect(vi.mocked(api.post)).toHaveBeenCalledWith(
        "/admin/routes",
        expect.objectContaining({ id: "new1", name: "新路线" }),
      ),
    )
    await waitFor(() => expect(screen.getByText("保存成功")).toBeInTheDocument())
  })

  it("edits an existing route via the modal form", async () => {
    setupGet()
    vi.mocked(api.put).mockResolvedValueOnce({ status: "ok" })
    render(
      <MemoryRouter>
        <RoutesTab />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("精华路线")).toBeInTheDocument())

    fireEvent.click(screen.getByText("编辑"))
    await screen.findByRole("textbox", { name: /名称/ })
    fireEvent.click(screen.getByRole("button", { name: /^ok$/i }))

    await waitFor(() =>
      expect(vi.mocked(api.put)).toHaveBeenCalledWith(
        "/admin/routes/r1",
        expect.objectContaining({ id: "r1", name: "精华路线" }),
      ),
    )
    await waitFor(() => expect(screen.getByText("保存成功")).toBeInTheDocument())
  })

  it("deletes a route and removes it from the table", async () => {
    setupGet()
    vi.mocked(api.delete).mockResolvedValueOnce({ status: "ok" })
    render(
      <MemoryRouter>
        <RoutesTab />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("精华路线")).toBeInTheDocument())

    fireEvent.click(screen.getByText("删除"))

    await waitFor(() =>
      expect(vi.mocked(api.delete)).toHaveBeenCalledWith("/admin/routes/r1"),
    )
    await waitFor(() => expect(screen.getByText("删除成功")).toBeInTheDocument())
    await waitFor(() =>
      expect(screen.queryByText("精华路线")).not.toBeInTheDocument(),
    )
  })

  it("imports routes from a json file", async () => {
    setupGet()
    vi.mocked(api.post).mockResolvedValueOnce({ created: 1, skipped: 0 })
    const { container } = render(
      <MemoryRouter>
        <RoutesTab />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("精华路线")).toBeInTheDocument())

    const fileInput = container.querySelector("#data-import") as HTMLInputElement
    expect(fileInput).not.toBeNull()
    const file = new File([JSON.stringify(routes)], "data.json", {
      type: "application/json",
    })
    await fireEvent.change(fileInput, { target: { files: [file] } })

    await waitFor(() =>
      expect(vi.mocked(api.post)).toHaveBeenCalledWith(
        "/admin/routes/import",
        expect.any(Array),
      ),
    )
    await waitFor(() => expect(screen.getByText("导入成功")).toBeInTheDocument())
  })

  it("renders empty table without crashing when no routes", async () => {
    setupGet([])
    render(
      <MemoryRouter>
        <RoutesTab />
      </MemoryRouter>,
    )
    await waitFor(() => expect(api.get).toHaveBeenCalled())
    expect(screen.queryByText("精华路线")).not.toBeInTheDocument()
  })

  it("shows error message when delete fails", async () => {
    setupGet()
    vi.mocked(api.delete).mockRejectedValueOnce(new Error("forbidden"))
    render(
      <MemoryRouter>
        <RoutesTab />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("精华路线")).toBeInTheDocument())

    fireEvent.click(screen.getByText("删除"))

    await waitFor(() => expect(screen.getByText("删除失败")).toBeInTheDocument())
  })

  it("does not fetch when scenicAreaId is null", async () => {
    useAdminStore.setState({ scenicAreaId: null })
    render(
      <MemoryRouter>
        <RoutesTab />
      </MemoryRouter>,
    )
    expect(vi.mocked(api.get)).not.toHaveBeenCalled()
  })
})
