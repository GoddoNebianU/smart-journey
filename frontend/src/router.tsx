import { lazy, type ReactNode } from "react"
import { createBrowserRouter, Navigate } from "react-router-dom"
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
  { path: "/", element: <Home /> },
  {
    element: <RequireScenicArea><ScenicAreaLayout /></RequireScenicArea>,
    children: [
      { path: "/chat", element: <Chat /> },
      { path: "/routes", element: <Routes /> },
      { path: "/routes/:id", element: <RouteDetail /> },
    ],
  },
  { path: "/admin/login", element: <Login /> },
  {
    path: "/admin",
    element: <RequireAuth><AdminLayout /></RequireAuth>,
    children: [
      { index: true, element: <Dashboard /> },
      { path: "knowledge", element: <Knowledge /> },
      { path: "data", element: <Data /> },
      { path: "reports", element: <Reports /> },
      { path: "settings", element: <Settings /> },
    ],
  },
])
