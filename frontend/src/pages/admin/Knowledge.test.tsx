import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor, fireEvent } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import userEvent from "@testing-library/user-event"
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
import Knowledge from "./Knowledge"

const docs = [
  {
    id: "d1",
    filename: "guide.pdf",
    file_type: "pdf",
    chunk_count: 12,
    status: "ready",
    uploaded_at: "2025-06-01 10:00",
  },
  {
    id: "d2",
    filename: "intro.docx",
    file_type: "docx",
    chunk_count: 5,
    status: "processing",
    uploaded_at: "2025-06-02 11:30",
  },
]

describe("Knowledge", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    useAdminStore.setState({
      apiKey: "test-key",
      isAuthenticated: true,
      scenicAreaId: "lingshan",
      scenicAreas: [{ id: "lingshan", name: "灵山胜境" }],
    })
  })

  it("renders the page title and upload button", () => {
    vi.mocked(api.get).mockResolvedValue({ docs: [] })
    render(
      <MemoryRouter>
        <Knowledge />
      </MemoryRouter>,
    )
    expect(screen.getByText("知识库管理")).toBeInTheDocument()
    expect(screen.getByRole("button", { name: /上传文档/ })).toBeInTheDocument()
  })

  it("renders table column headers", async () => {
    vi.mocked(api.get).mockResolvedValueOnce({ docs })
    render(
      <MemoryRouter>
        <Knowledge />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("文件名")).toBeInTheDocument())
    expect(screen.getByText("分块数")).toBeInTheDocument()
    expect(screen.getByText("状态")).toBeInTheDocument()
    expect(screen.getByText("上传时间")).toBeInTheDocument()
  })

  it("renders the document list and status tags after load", async () => {
    vi.mocked(api.get).mockResolvedValueOnce({ docs })
    render(
      <MemoryRouter>
        <Knowledge />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("guide.pdf")).toBeInTheDocument())
    expect(screen.getByText("intro.docx")).toBeInTheDocument()
    expect(screen.getByText("已就绪")).toBeInTheDocument()
    expect(screen.getByText("处理中")).toBeInTheDocument()
    expect(screen.getByText("12")).toBeInTheDocument()
  })

  it("renders delete button for each document row", async () => {
    vi.mocked(api.get).mockResolvedValueOnce({ docs })
    render(
      <MemoryRouter>
        <Knowledge />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("guide.pdf")).toBeInTheDocument())
    expect(screen.getAllByText("删除")).toHaveLength(2)
  })

  it("shows empty state when there are no documents", async () => {
    vi.mocked(api.get).mockResolvedValueOnce({ docs: [] })
    render(
      <MemoryRouter>
        <Knowledge />
      </MemoryRouter>,
    )
    await waitFor(() =>
      expect(screen.getByText(/暂无文档/)).toBeInTheDocument(),
    )
  })

  it("deletes a document and refreshes the list", async () => {
    vi.mocked(api.get).mockResolvedValue({ docs })
    vi.mocked(api.delete).mockResolvedValueOnce({ status: "ok" })
    render(
      <MemoryRouter>
        <Knowledge />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("guide.pdf")).toBeInTheDocument())

    const deleteButtons = screen.getAllByText("删除")
    const firstDelete = deleteButtons[0]
    if (!firstDelete) throw new Error("delete button not found")
    fireEvent.click(firstDelete)

    await waitFor(() =>
      expect(vi.mocked(api.delete)).toHaveBeenCalledWith("/admin/knowledge/d1"),
    )
    await waitFor(() =>
      expect(screen.getByText("删除成功")).toBeInTheDocument(),
    )
    // list reload re-issued
    expect(vi.mocked(api.get).mock.calls.length).toBeGreaterThanOrEqual(2)
  })

  it("uploads a document via the file input", async () => {
    vi.mocked(api.get).mockResolvedValue({ docs: [] })
    vi.mocked(api.upload).mockResolvedValueOnce({ id: "d3" })
    const { container } = render(
      <MemoryRouter>
        <Knowledge />
      </MemoryRouter>,
    )
    await waitFor(() =>
      expect(screen.getByText(/暂无文档/)).toBeInTheDocument(),
    )

    const input = container.querySelector(
      'input[type="file"]',
    ) as HTMLInputElement
    expect(input).not.toBeNull()
    const file = new File(["hello"], "test.pdf", { type: "application/pdf" })
    await userEvent.upload(input, file)

    await waitFor(() =>
      expect(vi.mocked(api.upload)).toHaveBeenCalledWith(
        "/admin/knowledge",
        expect.any(FormData),
      ),
    )
    await waitFor(() =>
      expect(screen.getByText("上传成功")).toBeInTheDocument(),
    )
  })

  it("shows error message when delete fails", async () => {
    vi.mocked(api.get).mockResolvedValue({ docs })
    vi.mocked(api.delete).mockRejectedValueOnce(new Error("forbidden"))
    render(
      <MemoryRouter>
        <Knowledge />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("guide.pdf")).toBeInTheDocument())
    const deleteButtons = screen.getAllByText("删除")
    const firstDelete = deleteButtons[0]
    if (!firstDelete) throw new Error("delete button not found")
    fireEvent.click(firstDelete)
    await waitFor(() =>
      expect(screen.getByText("删除失败")).toBeInTheDocument(),
    )
  })
})
