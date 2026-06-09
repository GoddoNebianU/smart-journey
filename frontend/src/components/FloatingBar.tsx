import { useNavigate, useLocation } from "react-router-dom"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { useChatStore } from "@/stores/chat"

/** 已合并到 FloatingNav 中，保留空壳避免修改已有 import */
export function FloatingTop() {
  return null
}

export function FloatingNav() {
  const navigate = useNavigate()
  const location = useLocation()
  const { scenicAreaId, scenicAreas, clearScenicAreaId } = useScenicAreaStore()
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
    <div className="fixed top-4 right-4 z-50 flex items-center gap-1 bg-background/80 backdrop-blur-sm rounded-full pl-1 pr-3 py-1 shadow-md border">
      <button
        onClick={() => navigate("/chat")}
        className={`rounded-full px-3 py-1.5 text-sm transition-colors ${isChat ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"}`}
      >
        💬 对话
      </button>
      <button
        onClick={() => navigate("/routes")}
        className={`rounded-full px-3 py-1.5 text-sm transition-colors ${isRoutes ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"}`}
      >
        🗺️ 路线
      </button>
      <button
        onClick={handleExit}
        className="rounded-full px-3 py-1.5 text-sm text-muted-foreground hover:text-foreground transition-colors"
      >
        🚪
      </button>
      {isChat && (
        <>
          <span className="mx-0.5 h-4 w-px bg-border" />
          <button
            onClick={() => setShowHuman(!showHuman)}
            className={`rounded-full px-3 py-1.5 text-sm transition-colors ${
              showHuman
                ? "bg-primary text-primary-foreground"
                : "text-muted-foreground hover:text-foreground"
            }`}
            title={showHuman ? "显示聊天记录" : "隐藏聊天记录，查看数字人"}
          >
            👁 {showHuman ? "显示聊天" : "沉浸模式"}
          </button>
        </>
      )}
      <span className="mx-1 h-4 w-px bg-border" />
      {currentArea && (
        <span className="text-xs text-muted-foreground">{currentArea.name}</span>
      )}
      <a href="/admin/login" className="text-muted-foreground hover:text-foreground transition-colors ml-1">
        ⚙️
      </a>
    </div>
  )
}
