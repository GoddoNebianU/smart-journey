import { describe, test, expect, beforeEach, vi } from "vitest"
import { render, screen, waitFor, cleanup } from "@testing-library/react"
import { Suspense } from "react"

// ============================================================
// Mock 懒加载页面 — 用带 data-testid 的桩组件替代，
// 这样可以通过 testid 判定路由实际渲染了哪个页面。
// ============================================================
vi.mock("@/pages/Home", () => ({
  default: () => <div data-testid="page-home">Home</div>,
}))
vi.mock("@/pages/Chat", () => ({
  default: () => <div data-testid="page-chat">Chat</div>,
}))
vi.mock("@/pages/Routes", () => ({
  default: () => <div data-testid="page-routes">Routes</div>,
}))
vi.mock("@/pages/RouteDetail", () => ({
  default: () => <div data-testid="page-route-detail">RouteDetail</div>,
}))
vi.mock("@/pages/admin/Login", () => ({
  default: () => <div data-testid="page-login">Login</div>,
}))
vi.mock("@/pages/admin/Dashboard", () => ({
  default: () => <div data-testid="page-dashboard">Dashboard</div>,
}))
vi.mock("@/pages/admin/Knowledge", () => ({
  default: () => <div>Knowledge</div>,
}))
vi.mock("@/pages/admin/Data", () => ({
  default: () => <div>Data</div>,
}))
vi.mock("@/pages/admin/Reports", () => ({
  default: () => <div>Reports</div>,
}))
vi.mock("@/pages/admin/Settings", () => ({
  default: () => <div>Settings</div>,
}))

// ============================================================
// Mock 布局组件 — 透传 Outlet，避免触发真实布局的副作用。
// 用 importActual 拿到真实 Outlet，确保子路由正常渲染。
// ============================================================
vi.mock("@/components/ScenicAreaLayout", async () => {
  const actual = await vi.importActual<typeof import("react-router-dom")>(
    "react-router-dom",
  )
  return {
    default: () => (
      <div data-testid="scenic-layout">
        <actual.Outlet />
      </div>
    ),
  }
})
vi.mock("@/components/admin/AdminLayout", async () => {
  const actual = await vi.importActual<typeof import("react-router-dom")>(
    "react-router-dom",
  )
  return {
    default: () => (
      <div data-testid="admin-layout">
        <actual.Outlet />
      </div>
    ),
  }
})

// ============================================================
// 真实导入被测 router 和 stores（不 mock store，通过 setState 控制）
// ============================================================
import { router } from "./router"
import { RouterProvider } from "react-router-dom"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { useAdminStore } from "@/stores/admin"

function renderRouter() {
  return render(
    <Suspense fallback={null}>
      <RouterProvider router={router} />
    </Suspense>,
  )
}

describe("Router guards", () => {
  beforeEach(async () => {
    // 重置 stores 到「游客未选景区 + 管理端未登录」的初始状态
    useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })
    useAdminStore.setState({
      apiKey: null,
      isAuthenticated: false,
      scenicAreaId: null,
      scenicAreas: [],
    })
    // 回到首页，避免上一个测试残留的位置干扰
    await router.navigate("/")
    cleanup()
  })

  test("未选景区访问 /chat 重定向到 /", async () => {
    renderRouter()
    await router.navigate("/chat")
    // RequireScenicArea 应重定向回首页
    await waitFor(() => {
      expect(screen.getByTestId("page-home")).toBeInTheDocument()
    })
    expect(screen.queryByTestId("page-chat")).not.toBeInTheDocument()
  })

  test("已选景区可以访问 /chat", async () => {
    useScenicAreaStore.setState({ scenicAreaId: "lingshan", scenicAreas: [] })
    renderRouter()
    await router.navigate("/chat")
    await waitFor(() => {
      expect(screen.getByTestId("page-chat")).toBeInTheDocument()
    })
    expect(screen.queryByTestId("page-home")).not.toBeInTheDocument()
  })

  test("未登录访问 /admin/knowledge 重定向到 /admin/login", async () => {
    renderRouter()
    await router.navigate("/admin/knowledge")
    // RequireAuth 应重定向到登录页
    await waitFor(() => {
      expect(screen.getByTestId("page-login")).toBeInTheDocument()
    })
    expect(screen.queryByTestId("page-dashboard")).not.toBeInTheDocument()
  })

  test("已登录可以访问 /admin (Dashboard)", async () => {
    useAdminStore.setState({
      apiKey: "test-key",
      isAuthenticated: true,
      scenicAreaId: null,
      scenicAreas: [],
    })
    renderRouter()
    await router.navigate("/admin")
    await waitFor(() => {
      expect(screen.getByTestId("page-dashboard")).toBeInTheDocument()
    })
    expect(screen.queryByTestId("page-login")).not.toBeInTheDocument()
  })

  test("/admin/login 渲染登录页（不经过 RequireAuth）", async () => {
    renderRouter()
    await router.navigate("/admin/login")
    await waitFor(() => {
      expect(screen.getByTestId("page-login")).toBeInTheDocument()
    })
  })

  test("未选景区访问 /routes 也被重定向到 /", async () => {
    renderRouter()
    await router.navigate("/routes")
    await waitFor(() => {
      expect(screen.getByTestId("page-home")).toBeInTheDocument()
    })
    expect(screen.queryByTestId("page-routes")).not.toBeInTheDocument()
  })
})
