import { useNavigate, useLocation, Outlet } from "react-router-dom"
import { Layout, Menu, Button } from "antd"
import {
  DashboardOutlined,
  BookOutlined,
  DatabaseOutlined,
  BarChartOutlined,
  SettingOutlined,
  LogoutOutlined,
} from "@ant-design/icons"
import { useScenicAreaStore } from "../../stores/scenicArea"

const { Header, Sider, Content } = Layout

const ADMIN_MENU_ITEMS = [
  { key: "/admin", icon: <DashboardOutlined />, label: "数据大屏" },
  { key: "/admin/knowledge", icon: <BookOutlined />, label: "知识库管理" },
  { key: "/admin/data", icon: <DatabaseOutlined />, label: "景区数据管理" },
  { key: "/admin/reports", icon: <BarChartOutlined />, label: "感受度报告" },
  { key: "/admin/settings", icon: <SettingOutlined />, label: "系统设置" },
]

export default function AdminLayout() {
  const navigate = useNavigate()
  const location = useLocation()
  const { scenicAreaId, scenicAreas, clearScenicAreaId } = useScenicAreaStore()
  const currentArea = scenicAreas.find((a) => a.id === scenicAreaId)

  function handleExit() {
    clearScenicAreaId()
    navigate("/")
  }

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider width={220} theme="dark">
        <div style={{ padding: "20px 24px", color: "#fff", fontSize: 18, fontWeight: 600 }}>
          智游天下
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={ADMIN_MENU_ITEMS}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      <Layout>
        <Header
          style={{
            background: "#fff",
            padding: "0 24px",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            borderBottom: "1px solid #f0f0f0",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <span style={{ fontWeight: 500 }}>管理端</span>
            {currentArea && (
              <span style={{ color: "#888", fontSize: 13 }}>
                当前景区：{currentArea.name}
              </span>
            )}
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <Button type="link" onClick={() => navigate("/chat")}>
              返回游客端
            </Button>
            <Button type="text" icon={<LogoutOutlined />} onClick={handleExit}>
              退出景区
            </Button>
          </div>
        </Header>
        <Content style={{ margin: 24 }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}
