import { useNavigate, useLocation, Link } from "react-router-dom"
import { useShallow } from "zustand/react/shallow"
import { LogOut, Settings, Eye, EyeOff } from "lucide-react"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { useChatStore } from "@/stores/chat"

/** 已合并到 FloatingNav 中，保留空壳避免修改已有 import */
export function FloatingTop() {
  return null
}

export function FloatingNav() {
  const navigate = useNavigate()
  const location = useLocation()
  const { scenicAreaId, scenicAreas, clearScenicAreaId } = useScenicAreaStore(
    useShallow((s) => ({
      scenicAreaId: s.scenicAreaId,
      scenicAreas: s.scenicAreas,
      clearScenicAreaId: s.clearScenicAreaId,
    })),
  )
  const showHuman = useChatStore((s) => s.showHuman)
  const setShowHuman = useChatStore((s) => s.setShowHuman)

  if (!scenicAreaId) return null

  const currentArea = scenicAreas.find((a) => a.id === scenicAreaId)

  const isChat = location.pathname === "/chat"
  const isRoutes = location.pathname.startsWith("/routes")

  function handleExit() {
    clearScenicAreaId()
    navigate("/")
  }

  return (
    <div className="fixed top-4 right-4 z-50 flex items-center gap-1 bg-background/80 backdrop-blur-sm rounded-full pl-1 pr-3 py-1 shadow-md border animate-slide-in">
      {/* 页面导航 */}
      <button
        onClick={() => navigate("/chat")}
        className={`rounded-full px-3 py-1.5 text-sm transition-all duration-200 ${isChat ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"}`}
      >
        对话
      </button>
      <button
        onClick={() => navigate("/routes")}
        className={`rounded-full px-3 py-1.5 text-sm transition-all duration-200 ${isRoutes ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"}`}
      >
        路线
      </button>

      <span className="mx-0.5 h-4 w-px bg-border" />

      {/* 退出景区 */}
      <button
        onClick={handleExit}
        className="rounded-full px-3 py-1.5 text-sm text-muted-foreground hover:text-foreground transition-all duration-200 inline-flex items-center gap-1 hover:bg-destructive/10"
        title="退出景区"
      >
        <LogOut className="h-3.5 w-3.5" />
        <span>退出</span>
      </button>

      <span className="mx-0.5 h-4 w-px bg-border" />

      {/* 当前景区名称 */}
      {currentArea && (
        <span className="text-xs text-muted-foreground px-1 animate-fade-in">{currentArea.name}</span>
      )}

      {/* 管理入口 */}
      <Link
        to="/admin/login"
        className="rounded-full px-2 py-1.5 text-sm text-muted-foreground hover:text-foreground transition-all duration-200 inline-flex items-center gap-1"
        title="管理后台"
      >
        <Settings className="h-3.5 w-3.5" />
        <span>管理</span>
      </Link>

      {/* 沉浸模式切换（仅在对话页显示，带滑入/滑出动画） */}
      <div
        className={`flex items-center gap-1 overflow-hidden transition-all duration-300 ease-out ${
          isChat ? "max-w-40 opacity-100" : "max-w-0 opacity-0"
        }`}
      >
        <span className="mx-0.5 h-4 w-px bg-border shrink-0" />
        <button
          onClick={() => setShowHuman(!showHuman)}
          className={`rounded-full px-3 py-1.5 text-sm transition-all duration-200 inline-flex items-center gap-1 shrink-0 ${
            showHuman
              ? "bg-primary text-primary-foreground"
              : "text-muted-foreground hover:text-foreground"
          }`}
          title={showHuman ? "显示聊天记录" : "隐藏聊天记录，查看数字人"}
        >
          <span className="transition-transform duration-200" style={{ transform: `rotate(${showHuman ? 0 : 180}deg)` }}>
            {showHuman ? <Eye className="h-3.5 w-3.5" /> : <EyeOff className="h-3.5 w-3.5" />}
          </span>
          <span className="transition-opacity duration-200">
            {showHuman ? "显示聊天" : "沉浸模式"}
          </span>
        </button>
      </div>
    </div>
  )
}
