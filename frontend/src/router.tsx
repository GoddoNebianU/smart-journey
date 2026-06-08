import { lazy } from "react"
import { createBrowserRouter, Navigate } from "react-router-dom"
import { AppLayout } from "@/components/layout/AppLayout"

const Home = lazy(() => import("@/pages/Home"))
const Chat = lazy(() => import("@/pages/Chat"))
const Routes = lazy(() => import("@/pages/Routes"))
const RouteDetail = lazy(() => import("@/pages/RouteDetail"))
const Dashboard = lazy(() => import("@/pages/admin/Dashboard"))
const Knowledge = lazy(() => import("@/pages/admin/Knowledge"))
const Data = lazy(() => import("@/pages/admin/Data"))
const Reports = lazy(() => import("@/pages/admin/Reports"))
const Settings = lazy(() => import("@/pages/admin/Settings"))

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppLayout><Home /></AppLayout>,
  },
  {
    path: "/chat",
    element: <AppLayout><Chat /></AppLayout>,
  },
  {
    path: "/routes",
    element: <AppLayout><Routes /></AppLayout>,
  },
  {
    path: "/routes/:id",
    element: <AppLayout><RouteDetail /></AppLayout>,
  },
  {
    path: "/admin",
    element: <AppLayout><Dashboard /></AppLayout>,
  },
  {
    path: "/admin/knowledge",
    element: <AppLayout><Knowledge /></AppLayout>,
  },
  {
    path: "/admin/data",
    element: <AppLayout><Data /></AppLayout>,
  },
  {
    path: "/admin/reports",
    element: <AppLayout><Reports /></AppLayout>,
  },
  {
    path: "/admin/settings",
    element: <AppLayout><Settings /></AppLayout>,
  },
  {
    path: "*",
    element: <Navigate to="/" replace />,
  },
])
