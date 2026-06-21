import { useEffect } from "react"
import { useNavigate, Link } from "react-router-dom"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { api } from "@/lib/api"
import { handleApiError } from "@/lib/error"
import type { ScenicAreaListResponse } from "@/types"

export default function Home() {
  const navigate = useNavigate()
  const scenicAreas = useScenicAreaStore((s) => s.scenicAreas)
  const setScenicAreas = useScenicAreaStore((s) => s.setScenicAreas)
  const setScenicAreaId = useScenicAreaStore((s) => s.setScenicAreaId)

  useEffect(() => {
    api.get<ScenicAreaListResponse>("/scenic-areas")
      .then((data) => setScenicAreas(data.areas || []))
      .catch((err) => handleApiError(err, "加载景区列表失败"))
  }, [setScenicAreas])

  function handleSelect(id: string) {
    setScenicAreaId(id)
    navigate("/chat")
  }

  return (
    <div className="flex flex-col items-center justify-center min-h-screen p-4">
      <div className="text-center space-y-4 mb-12">
        <h1 className="text-5xl font-bold tracking-tight">智游天下</h1>
        <p className="text-xl text-muted-foreground max-w-lg">
          多模态数字人一站式智慧文旅系统
        </p>
        <p className="text-muted-foreground">请选择景区开始体验</p>
      </div>

      {scenicAreas.length === 0 && (
        <p className="text-muted-foreground animate-pulse">正在加载景区列表...</p>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 max-w-4xl w-full">
        {scenicAreas.map((area) => (
          <div
            key={area.id}
            className="rounded-xl border bg-card p-6 cursor-pointer hover:shadow-lg hover:border-primary transition-all"
            onClick={() => handleSelect(area.id)}
          >
            <h3 className="text-lg font-semibold mb-2">{area.name}</h3>
            <p className="text-sm text-muted-foreground line-clamp-2">{area.description}</p>
            <p className="text-xs text-muted-foreground mt-3">{area.attraction_count} 个景点</p>
          </div>
        ))}
      </div>

      <Link to="/admin/login" className="mt-12 text-xs text-muted-foreground hover:text-foreground transition-colors">
        管理端
      </Link>
    </div>
  )
}
