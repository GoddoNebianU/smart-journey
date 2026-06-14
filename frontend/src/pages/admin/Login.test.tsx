import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, fireEvent, waitFor } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { useAdminStore } from "@/stores/admin"

const mockNavigate = vi.fn()

vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual<typeof import("react-router-dom")>("react-router-dom")
  return { ...actual, useNavigate: () => mockNavigate }
})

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
import Login from "./Login"

describe("Login", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockNavigate.mockClear()
    useAdminStore.setState({
      apiKey: null,
      isAuthenticated: false,
      scenicAreaId: null,
      scenicAreas: [],
    })
  })

  it("renders login form with title, API Key input and submit button", () => {
    render(
      <MemoryRouter>
        <Login />
      </MemoryRouter>,
    )
    expect(screen.getByText("管理后台登录")).toBeInTheDocument()
    expect(screen.getByText("请输入管理密钥")).toBeInTheDocument()
    expect(screen.getByPlaceholderText("API Key")).toBeInTheDocument()
    expect(screen.getByRole("button", { name: "验证登录" })).toBeInTheDocument()
  })

  it("submits api key, logs into store and navigates on success", async () => {
    vi.mocked(api.post).mockResolvedValueOnce({ status: "ok" })
    render(
      <MemoryRouter>
        <Login />
      </MemoryRouter>,
    )

    fireEvent.change(screen.getByPlaceholderText("API Key"), {
      target: { value: "my-secret-key" },
    })
    fireEvent.click(screen.getByRole("button", { name: "验证登录" }))

    await waitFor(() => {
      expect(vi.mocked(api.post)).toHaveBeenCalledWith("/admin/verify", {
        api_key: "my-secret-key",
      })
    })
    await waitFor(() => {
      expect(useAdminStore.getState().apiKey).toBe("my-secret-key")
      expect(useAdminStore.getState().isAuthenticated).toBe(true)
    })
    expect(mockNavigate).toHaveBeenCalledWith("/admin")
  })

  it("shows error alert and does not navigate when verify fails", async () => {
    vi.mocked(api.post).mockRejectedValueOnce(new Error("invalid key"))
    render(
      <MemoryRouter>
        <Login />
      </MemoryRouter>,
    )

    fireEvent.change(screen.getByPlaceholderText("API Key"), {
      target: { value: "bad-key" },
    })
    fireEvent.click(screen.getByRole("button", { name: "验证登录" }))

    await waitFor(() => {
      expect(screen.getByText("密钥无效或连接失败")).toBeInTheDocument()
    })
    expect(mockNavigate).not.toHaveBeenCalled()
    expect(useAdminStore.getState().isAuthenticated).toBe(false)
  })

  it("clears the error when the user types again", async () => {
    vi.mocked(api.post).mockRejectedValueOnce(new Error("invalid key"))
    render(
      <MemoryRouter>
        <Login />
      </MemoryRouter>,
    )

    const input = screen.getByPlaceholderText("API Key")
    fireEvent.change(input, { target: { value: "bad-key" } })
    fireEvent.click(screen.getByRole("button", { name: "验证登录" }))

    await waitFor(() =>
      expect(screen.getByText("密钥无效或连接失败")).toBeInTheDocument(),
    )

    fireEvent.change(input, { target: { value: "x" } })
    expect(screen.queryByText("密钥无效或连接失败")).not.toBeInTheDocument()
  })
})
