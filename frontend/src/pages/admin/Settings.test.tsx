import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor, fireEvent } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import userEvent from "@testing-library/user-event"
import { useAdminStore } from "@/stores/admin"
import type { AvatarConfig } from "@/types"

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
import Settings from "./Settings"

const avatarConfig: AvatarConfig = {
  id: "1",
  name: "小灵",
  avatar_url: null,
  voice_id: "bella",
  voice_speed: 1.0,
  is_active: true,
}

describe("Settings", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    useAdminStore.setState({
      apiKey: "test-key",
      isAuthenticated: true,
      scenicAreaId: "lingshan",
      scenicAreas: [{ id: "lingshan", name: "灵山胜境" }],
    })
  })

  it("renders the page title and section cards", async () => {
    vi.mocked(api.get).mockResolvedValueOnce(avatarConfig)
    render(
      <MemoryRouter>
        <Settings />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("系统设置")).toBeInTheDocument())
    expect(screen.getByText("数字人配置")).toBeInTheDocument()
    expect(screen.getByText("API 密钥")).toBeInTheDocument()
  })

  it("loads and displays the avatar config fields", async () => {
    vi.mocked(api.get).mockResolvedValueOnce(avatarConfig)
    render(
      <MemoryRouter>
        <Settings />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("小灵")).toBeInTheDocument())
    expect(screen.getByText("bella")).toBeInTheDocument()
    expect(screen.getByText("1x")).toBeInTheDocument()
    expect(screen.getByText("已激活")).toBeInTheDocument()
  })

  it("renders the edit and upload buttons in display mode", async () => {
    vi.mocked(api.get).mockResolvedValueOnce(avatarConfig)
    render(
      <MemoryRouter>
        <Settings />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("小灵")).toBeInTheDocument())
    expect(screen.getByText("修改配置")).toBeInTheDocument()
    expect(screen.getByText("上传形象图片")).toBeInTheDocument()
  })

  it("shows dash placeholders and 未激活 for an empty config", async () => {
    vi.mocked(api.get).mockResolvedValueOnce({
      id: "1",
      name: "",
      avatar_url: null,
      voice_id: "",
      voice_speed: 0,
      is_active: false,
    })
    render(
      <MemoryRouter>
        <Settings />
      </MemoryRouter>,
    )
    await waitFor(() =>
      expect(screen.getAllByText("—").length).toBeGreaterThan(0),
    )
    expect(screen.getByText("未激活")).toBeInTheDocument()
  })

  it("enters edit mode, saves and shows success message", async () => {
    vi.mocked(api.get).mockResolvedValue(avatarConfig)
    vi.mocked(api.put).mockResolvedValueOnce({ status: "ok" })
    render(
      <MemoryRouter>
        <Settings />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("小灵")).toBeInTheDocument())

    fireEvent.click(screen.getByText("修改配置"))

    await screen.findByRole("textbox", { name: /名称/ })
    fireEvent.click(screen.getByRole("button", { name: /保\s*存/ }))

    await waitFor(() =>
      expect(vi.mocked(api.put)).toHaveBeenCalledWith(
        "/admin/avatar",
        expect.objectContaining({ name: "小灵" }),
      ),
    )
    await waitFor(() =>
      expect(screen.getByText("保存成功")).toBeInTheDocument(),
    )
  })

  it("uploads an avatar image via the file input", async () => {
    vi.mocked(api.get).mockResolvedValue(avatarConfig)
    vi.mocked(api.upload).mockResolvedValueOnce({ status: "ok" })
    const { container } = render(
      <MemoryRouter>
        <Settings />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByText("小灵")).toBeInTheDocument())

    const input = container.querySelector(
      'input[type="file"]',
    ) as HTMLInputElement
    expect(input).not.toBeNull()
    const file = new File(["img"], "avatar.png", { type: "image/png" })
    await userEvent.upload(input, file)

    await waitFor(() =>
      expect(vi.mocked(api.upload)).toHaveBeenCalledWith(
        "/admin/avatar/image",
        expect.any(FormData),
      ),
    )
    await waitFor(() =>
      expect(screen.getByText("形象图片上传成功")).toBeInTheDocument(),
    )
  })

  it("displays the masked api key when set", async () => {
    vi.mocked(api.get).mockResolvedValueOnce(avatarConfig)
    render(
      <MemoryRouter>
        <Settings />
      </MemoryRouter>,
    )
    await waitFor(() =>
      expect(screen.getByText("••••••••")).toBeInTheDocument(),
    )
  })

  it("shows 未设置 when api key is absent", async () => {
    useAdminStore.setState({ apiKey: null })
    vi.mocked(api.get).mockResolvedValueOnce(avatarConfig)
    render(
      <MemoryRouter>
        <Settings />
      </MemoryRouter>,
    )
    await waitFor(() =>
      expect(screen.getByText("未设置")).toBeInTheDocument(),
    )
  })
})
