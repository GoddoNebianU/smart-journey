import { lazy, type ReactNode } from "react"
import { createBrowserRouter, Navigate } from "react-router-dom"
import { useScenicAreaStore } from "@/stores/scenicArea"

const Home = lazy(() => import("@/pages/Home"))
const Chat = lazy(() => import("@/pages/Chat"))
const Routes = lazy(() => import("@/pages/Routes"))
const RouteDetail = lazy(() => import("@/pages/RouteDetail"))

function RequireScenicArea({ children }: { children: ReactNode }) {
  const scenicAreaId = useScenicAreaStore((s) => s.scenicAreaId)
  if (!scenicAreaId) return <Navigate to="/" replace />
  return <>{children}</>
}

export const router = createBrowserRouter([
  {
    path: "/",
    element: <Home />,
  },
  {
    path: "/chat",
    element: <RequireScenicArea><Chat /></RequireScenicArea>,
  },
  {
    path: "/routes",
    element: <RequireScenicArea><Routes /></RequireScenicArea>,
  },
  {
    path: "/routes/:id",
    element: <RequireScenicArea><RouteDetail /></RequireScenicArea>,
  },
])
