import { lazy, type ReactNode } from "react"
import { createBrowserRouter, Navigate } from "react-router-dom"
import { HomeLayout } from "@/components/layout/AppLayout"
import { TouristLayout } from "@/components/layout/AppLayout"
import AdminLayout from "@/components/admin/AdminLayout"
import { useAdminStore } from "@/stores/admin"
import { useScenicAreaStore } from "@/stores/scenicArea"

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

function RequireAuthAndArea({ children }: { children: ReactNode }) {
  const isAuthenticated = useAdminStore((s) => s.isAuthenticated)
  const scenicAreaId = useAdminStore((s) => s.scenicAreaId)
  if (!isAuthenticated) return <Navigate to="/admin/login" replace />
  if (!scenicAreaId) return <Navigate to="/admin/login" replace />
  return <>{children}</>
}

export const router = createBrowserRouter([
  {
    path: "/",
    element: <HomeLayout><Home /></HomeLayout>,
  },
  {
    path: "/chat",
    element: <TouristLayout><RequireScenicArea><Chat /></RequireScenicArea></TouristLayout>,
  },
  {
    path: "/routes",
    element: <TouristLayout><RequireScenicArea><Routes /></RequireScenicArea></TouristLayout>,
  },
  {
    path: "/routes/:id",
    element: <TouristLayout><RequireScenicArea><RouteDetail /></RequireScenicArea></TouristLayout>,
  },
  {
    path: "/admin/login",
    element: <Login />,
  },
  {
    path: "/admin",
    element: <RequireAuthAndArea><AdminLayout /></RequireAuthAndArea>,
    children: [
      { index: true, element: <Dashboard /> },
      { path: "knowledge", element: <Knowledge /> },
      { path: "data", element: <Data /> },
      { path: "reports", element: <Reports /> },
      { path: "settings", element: <Settings /> },
    ],
  },
])
