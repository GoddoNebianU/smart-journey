import { useNavigate, useLocation } from "react-router-dom"
import { useScenicAreaStore } from "@/stores/scenicArea"

export function FloatingTop() {
  const { scenicAreaId, scenicAreas } = useScenicAreaStore()
  if (!scenicAreaId) return null

  const currentArea = scenicAreas.find((a) => a.id === scenicAreaId)

  return (
    <div className="fixed top-4 right-4 z-50 flex items-center gap-3 bg-background/80 backdrop-blur-sm rounded-full px-4 py-2 text-sm shadow-sm border">
      {currentArea && (
        <span className="text-muted-foreground">{currentArea.name}</span>
      )}
      <a href="/admin/login" className="text-muted-foreground hover:text-foreground transition-colors">
        ⚙️
      </a>
    </div>
  )
}

export function FloatingNav() {
  const navigate = useNavigate()
  const location = useLocation()
  const { scenicAreaId, clearScenicAreaId } = useScenicAreaStore()

  if (!scenicAreaId) return null

  const isChat = location.pathname === "/chat"
  const isRoutes = location.pathname.startsWith("/routes")

  function handleExit() {
    clearScenicAreaId()
    navigate("/")
  }

  return (
    <div className="fixed bottom-6 left-1/2 -translate-x-1/2 z-50 flex items-center gap-1 bg-background/80 backdrop-blur-sm rounded-full px-2 py-1 shadow-md border">
      <button
        onClick={() => navigate("/chat")}
        className={`rounded-full px-4 py-2 text-sm transition-colors ${isChat ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"}`}
      >
        💬 对话
      </button>
      <button
        onClick={() => navigate("/routes")}
        className={`rounded-full px-4 py-2 text-sm transition-colors ${isRoutes ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"}`}
      >
        🗺️ 路线
      </button>
      <button
        onClick={handleExit}
        className="rounded-full px-4 py-2 text-sm text-muted-foreground hover:text-foreground transition-colors"
      >
        🚪
      </button>
    </div>
  )
}
