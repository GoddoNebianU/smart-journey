import { lazy, Suspense, type ReactNode } from "react"
import { createBrowserRouter, Navigate } from "react-router-dom"
import { Spin } from "antd"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { useAdminStore } from "@/stores/admin"
import AdminLayout from "@/components/admin/AdminLayout"
import ScenicAreaLayout from "@/components/ScenicAreaLayout"

const Home = lazy(() => import("@/pages/Home"))
const Chat = lazy(() => import("@/pages/Chat"))
const Routes = lazy(() => import("@/pages/Routes"))
const RouteDetail = lazy(() => import("@/pages/RouteDetail"))
const Login = lazy(() => import("@/pages/admin/Login"))
const Dashboard = lazy(() => import("@/pages/admin/Dashboard"))
const Knowledge = lazy(() => import("@/pages/admin/Knowledge"))
const Data = lazy(() => import("@/pages/admin/Data"))
const Reports = lazy(() => import("@/pages/admin/Reports"))
const Settings = lazy(() => import("@/pages/admin/Settings"))

function RouteLoading() {
  return (
    <div style={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "100vh" }}>
      <Spin size="large" />
    </div>
  )
}

function Lazy({ children }: { children: ReactNode }) {
  return <Suspense fallback={<RouteLoading />}>{children}</Suspense>
}

function RequireScenicArea({ children }: { children: ReactNode }) {
  const scenicAreaId = useScenicAreaStore((s) => s.scenicAreaId)
  if (!scenicAreaId) return <Navigate to="/" replace />
  return <>{children}</>
}

function RequireAuth({ children }: { children: ReactNode }) {
  const isAuthenticated = useAdminStore((s) => s.isAuthenticated)
  if (!isAuthenticated) return <Navigate to="/admin/login" replace />
  return <>{children}</>
}

export const router = createBrowserRouter([
  { path: "/", element: <Lazy><Home /></Lazy> },
  {
    element: <RequireScenicArea><ScenicAreaLayout /></RequireScenicArea>,
    children: [
      { path: "/chat", element: <Lazy><Chat /></Lazy> },
      { path: "/routes", element: <Lazy><Routes /></Lazy> },
      { path: "/routes/:id", element: <Lazy><RouteDetail /></Lazy> },
    ],
  },
  { path: "/admin/login", element: <Lazy><Login /></Lazy> },
  {
    path: "/admin",
    element: <RequireAuth><AdminLayout /></RequireAuth>,
    children: [
      { index: true, element: <Lazy><Dashboard /></Lazy> },
      { path: "knowledge", element: <Lazy><Knowledge /></Lazy> },
      { path: "data", element: <Lazy><Data /></Lazy> },
      { path: "reports", element: <Lazy><Reports /></Lazy> },
      { path: "settings", element: <Lazy><Settings /></Lazy> },
    ],
  },
])
