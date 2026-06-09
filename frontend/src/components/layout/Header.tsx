import { Link, useNavigate } from "react-router-dom"
import { useScenicAreaStore } from "../../stores/scenicArea"

type HeaderVariant = "home" | "tourist" | "admin"

interface HeaderProps {
  variant: HeaderVariant
}

export function Header({ variant }: HeaderProps) {
  return (
    <header className="bg-card border-b border-border px-6 py-4">
      <div className="flex items-center justify-between">
        {variant === "home" && <HomeHeaderContent />}
        {variant === "tourist" && <TouristHeaderContent />}
        {variant === "admin" && <AdminHeaderContent />}
      </div>
    </header>
  )
}

function HomeHeaderContent() {
  return (
    <>
      <h1 className="text-xl font-semibold text-foreground">智游天下</h1>
      <Link to="/login" className="text-sm text-muted-foreground hover:text-foreground">
        管理端
      </Link>
    </>
  )
}

function TouristHeaderContent() {
  const navigate = useNavigate()
  const { scenicAreaId, scenicAreas, clearScenicAreaId } = useScenicAreaStore()
  const currentArea = scenicAreas.find((a) => a.id === scenicAreaId)

  function handleExit() {
    clearScenicAreaId()
    navigate("/")
  }

  return (
    <>
      <div className="flex items-center gap-4">
        <h1
          className="text-xl font-semibold text-foreground cursor-pointer hover:text-primary transition-colors"
          onClick={() => navigate("/")}
        >
          智游天下
        </h1>
        {currentArea && (
          <span className="text-sm text-muted-foreground">
            当前：{currentArea.name}
          </span>
        )}
      </div>
      <div className="flex items-center space-x-4">
        <button
          onClick={handleExit}
          className="text-sm text-muted-foreground hover:text-foreground transition-colors"
        >
          退出景区
        </button>
        <Link to="/admin" className="text-sm text-muted-foreground hover:text-foreground">
          管理端
        </Link>
      </div>
    </>
  )
}

function AdminHeaderContent() {
  const navigate = useNavigate()
  const { scenicAreaId, scenicAreas, clearScenicAreaId } = useScenicAreaStore()
  const currentArea = scenicAreas.find((a) => a.id === scenicAreaId)

  function handleExit() {
    clearScenicAreaId()
    navigate("/")
  }

  return (
    <>
      <div className="flex items-center gap-4">
        <h1 className="text-xl font-semibold text-foreground">管理端</h1>
        {currentArea && (
          <span className="text-sm text-muted-foreground">
            当前：{currentArea.name}
          </span>
        )}
      </div>
      <div className="flex items-center space-x-4">
        <button
          onClick={handleExit}
          className="text-sm text-muted-foreground hover:text-foreground transition-colors"
        >
          退出景区
        </button>
        <Link to="/chat" className="text-sm text-muted-foreground hover:text-foreground">
          返回游客端
        </Link>
        <div className="flex items-center space-x-2">
          <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center">
            <span className="text-sm font-medium text-primary">A</span>
          </div>
          <div>
            <p className="text-sm font-medium text-foreground">管理员</p>
            <p className="text-xs text-muted-foreground">admin@smart-journey.com</p>
          </div>
        </div>
      </div>
    </>
  )
}
