import { useRef, useEffect, useState } from "react"
import { Outlet, useLocation } from "react-router-dom"
import { FloatingTop, FloatingNav } from "@/components/FloatingBar"

/** 页面路由的导航顺序，用于判断镜头平移方向 */
const ROUTE_ORDER: Record<string, number> = {
  "/chat": 0,
  "/routes": 1,
}

function getRouteLevel(pathname: string): number {
  for (const [prefix, level] of Object.entries(ROUTE_ORDER)) {
    if (pathname.startsWith(prefix)) return level
  }
  return -1
}

export default function ScenicAreaLayout() {
  const location = useLocation()
  const prevPath = useRef(location.pathname)
  const [direction, setDirection] = useState<"from-right" | "from-left">("from-right")
  const [transitionKey, setTransitionKey] = useState(0)

  useEffect(() => {
    if (location.pathname !== prevPath.current) {
      const prevLevel = getRouteLevel(prevPath.current)
      const currLevel = getRouteLevel(location.pathname)

      // 镜头移动方向：去更深/同级右侧的页面 → 左移（从右滑入）
      // 回到更浅的页面 → 右移（从左滑入）
      const isForward = currLevel >= 0 && prevLevel >= 0 && currLevel > prevLevel
      const isBack = currLevel >= 0 && prevLevel >= 0 && currLevel < prevLevel

      if (isForward) {
        setDirection("from-right")
      } else if (isBack) {
        setDirection("from-left")
      }
      // 同级（如 routes ↔ routes/123）不做大幅动画

      prevPath.current = location.pathname
      setTransitionKey((k) => k + 1)
    }
  }, [location.pathname])

  const isDetail = location.pathname.startsWith("/routes/") && location.pathname !== "/routes"

  return (
    <div className="min-h-screen relative overflow-hidden">
      <div
        key={isDetail ? undefined : transitionKey}
        className={
          isDetail
            ? ""
            : direction === "from-right"
              ? "animate-slide-in-from-right"
              : "animate-slide-in-from-left"
        }
      >
        <Outlet />
      </div>
      <FloatingTop />
      <FloatingNav />
    </div>
  )
}
