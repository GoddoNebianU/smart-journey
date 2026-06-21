import { render, screen } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { vi, describe, it, expect, beforeEach } from "vitest"
import AdminLayout from "./AdminLayout"

// Mutable store state for per-test overrides
const mockStoreState = {
  scenicAreaId: null as string | null,
  scenicAreas: [] as { id: string; name: string }[],
  setScenicAreaId: vi.fn(),
  loadScenicAreas: vi.fn(),
}

vi.mock("../../stores/admin", () => ({
  useAdminStore: vi.fn(() => mockStoreState),
}))

// Mock react-router-dom hooks
vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual("react-router-dom")
  return {
    ...actual,
    useNavigate: vi.fn(() => vi.fn()),
    useLocation: vi.fn(() => ({ pathname: "/admin" })),
  }
})

// Mock antd with Layout sub-components
vi.mock("antd", async () => {
  const React: typeof import("react") = await vi.importActual("react")

  type Props = { children?: React.ReactNode }
  const Sider = ({ children }: Props) =>
    React.createElement("div", { "data-testid": "sider" }, children)
  const Header = ({ children }: Props) =>
    React.createElement("div", { "data-testid": "header" }, children)
  const Content = ({ children }: Props) =>
    React.createElement("div", { "data-testid": "content" }, children)

  const Layout = Object.assign(
    ({ children }: Props) =>
      React.createElement("div", {}, children),
    { Sider, Header, Content },
  )

  return {
    Layout,
    Menu: ({ items, onClick }: { items?: Array<{ key: string; label: string }>; onClick?: (e: { key: string }) => void }) =>
      React.createElement(
        "div",
        { "data-testid": "menu" },
        items?.map((item) =>
          React.createElement(
            "div",
            { key: item.key, onClick: () => onClick?.({ key: item.key }) },
            item.label,
          ),
        ),
      ),
    Button: ({ children, onClick }: { children?: React.ReactNode; onClick?: () => void }) =>
      React.createElement("button", { onClick }, children),
    Select: ({ value, placeholder, onChange, options }: {
      value?: string
      placeholder?: string
      onChange?: (v: string) => void
      options?: Array<{ value: string; label: string }>
    }) =>
      React.createElement(
        "select",
        {
          "data-testid": "scenic-select",
          value: value || "",
          onChange: (e: React.ChangeEvent<HTMLSelectElement>) => onChange?.(e.target.value),
        },
        React.createElement("option", { value: "" }, placeholder),
        options?.map((option) =>
          React.createElement(
            "option",
            { key: option.value, value: option.value },
            option.label,
          ),
        ),
      ),
  }
})

vi.mock("@ant-design/icons", async () => {
  const React: typeof import("react") = await vi.importActual("react")
  return {
    DashboardOutlined: () => React.createElement("span", null, "DashboardIcon"),
    BookOutlined: () => React.createElement("span", null, "BookIcon"),
    DatabaseOutlined: () => React.createElement("span", null, "DatabaseIcon"),
    BarChartOutlined: () => React.createElement("span", null, "BarChartIcon"),
    SettingOutlined: () => React.createElement("span", null, "SettingIcon"),
  }
})

describe("AdminLayout", () => {
  beforeEach(() => {
    mockStoreState.scenicAreaId = null
    mockStoreState.scenicAreas = []
    mockStoreState.setScenicAreaId = vi.fn()
    mockStoreState.loadScenicAreas = vi.fn()
  })

  it("renders '智游天下' branding text", () => {
    render(
      <MemoryRouter>
        <AdminLayout />
      </MemoryRouter>,
    )
    expect(screen.getByText("智游天下")).toBeInTheDocument()
  })

  it("renders '返回游客端' button", () => {
    render(
      <MemoryRouter>
        <AdminLayout />
      </MemoryRouter>,
    )
    expect(screen.getByText("返回游客端")).toBeInTheDocument()
  })

  it("renders '请先选择一个景区开始管理' when scenicAreaId is null", () => {
    render(
      <MemoryRouter>
        <AdminLayout />
      </MemoryRouter>,
    )
    expect(screen.getByText("请先选择一个景区开始管理")).toBeInTheDocument()
  })

  it("does not show empty-state when scenicAreaId is set", () => {
    mockStoreState.scenicAreaId = "lingshan"
    render(
      <MemoryRouter>
        <AdminLayout />
      </MemoryRouter>,
    )
    expect(screen.queryByText("请先选择一个景区开始管理")).not.toBeInTheDocument()
  })

  it("renders Select with scenic area options", () => {
    mockStoreState.scenicAreas = [
      { id: "1", name: "景区1" },
      { id: "2", name: "景区2" },
    ]
    render(
      <MemoryRouter>
        <AdminLayout />
      </MemoryRouter>,
    )
    expect(screen.getByText("景区1")).toBeInTheDocument()
    expect(screen.getByText("景区2")).toBeInTheDocument()
  })

  it("calls loadScenicAreas when scenicAreas is empty", () => {
    const loadFn = vi.fn()
    mockStoreState.loadScenicAreas = loadFn
    render(
      <MemoryRouter>
        <AdminLayout />
      </MemoryRouter>,
    )
    expect(loadFn).toHaveBeenCalled()
  })
})
