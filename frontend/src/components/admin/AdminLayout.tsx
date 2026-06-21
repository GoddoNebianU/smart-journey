import { useEffect } from "react"
import { useNavigate, useLocation, Outlet } from "react-router-dom"
import { Layout, Menu, Button, Select } from "antd"
import { useShallow } from "zustand/react/shallow"
import {
  DashboardOutlined,
  BookOutlined,
  DatabaseOutlined,
  BarChartOutlined,
  SettingOutlined,
} from "@ant-design/icons"
import { useAdminStore } from "../../stores/admin"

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
  const { scenicAreaId, scenicAreas, setScenicAreaId, loadScenicAreas } = useAdminStore(
    useShallow((s) => ({
      scenicAreaId: s.scenicAreaId,
      scenicAreas: s.scenicAreas,
      setScenicAreaId: s.setScenicAreaId,
      loadScenicAreas: s.loadScenicAreas,
    })),
  )

  useEffect(() => {
    if (scenicAreas.length === 0) {
      loadScenicAreas()
    }
  }, [scenicAreas.length, loadScenicAreas])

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
            <Select
              value={scenicAreaId}
              placeholder="选择景区"
              style={{ width: 180 }}
              onChange={setScenicAreaId}
              options={scenicAreas.map((a) => ({ value: a.id, label: a.name }))}
              allowClear={false}
            />
          </div>
          <Button type="link" onClick={() => navigate("/chat")}>
            返回游客端
          </Button>
        </Header>
        <Content style={{ margin: 24 }}>
          {scenicAreaId ? <Outlet /> : (
            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", minHeight: 400, color: "#999" }}>
              <span style={{ fontSize: 32, marginBottom: 16, opacity: 0.3 }}>◇</span>
              <p style={{ fontSize: 16 }}>请先选择一个景区开始管理</p>
            </div>
          )}
        </Content>
      </Layout>
    </Layout>
  )
}
