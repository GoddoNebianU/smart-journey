import { useEffect } from "react"
import { useNavigate } from "react-router-dom"
import { Card } from "@/components/ui/card"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { api } from "@/lib/api"

export default function Home() {
  const navigate = useNavigate()
  const { scenicAreas, setScenicAreas, setScenicAreaId } = useScenicAreaStore()

  useEffect(() => {
    api.get<{ areas: Array<{ id: string; name: string; description: string; attraction_count: number }> }>("/scenic-areas")
      .then((data) => {
        setScenicAreas(data.areas || [])
      })
      .catch(() => {})
  }, [])

  function handleSelect(id: string) {
    setScenicAreaId(id)
    navigate("/chat")
  }

  return (
    <div className="flex flex-col items-center justify-center min-h-[80vh] gap-8">
      <div className="text-center space-y-4">
        <h1 className="text-5xl font-bold tracking-tight">智游天下</h1>
        <p className="text-xl text-muted-foreground max-w-lg">
          多模态数字人一站式智慧文旅系统
        </p>
        <p className="text-muted-foreground">请选择景区开始体验</p>
      </div>

      {scenicAreas.length === 0 && (
        <p className="text-muted-foreground animate-pulse">正在加载景区列表...</p>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 max-w-4xl w-full px-4">
        {scenicAreas.map((area) => (
          <Card
            key={area.id}
            className="p-6 cursor-pointer hover:shadow-lg hover:border-primary transition-all"
            onClick={() => handleSelect(area.id)}
          >
            <h3 className="text-lg font-semibold mb-2">{area.name}</h3>
            <p className="text-sm text-muted-foreground line-clamp-2">{area.description}</p>
            <p className="text-xs text-muted-foreground mt-3">{area.attraction_count} 个景点</p>
          </Card>
        ))}
      </div>

      <div className="grid grid-cols-3 gap-6 mt-4 max-w-3xl">
        <div className="p-4 text-center">
          <div className="text-3xl mb-2">🗣️</div>
          <h3 className="font-semibold text-sm">智能问答</h3>
        </div>
        <div className="p-4 text-center">
          <div className="text-3xl mb-2">🗺️</div>
          <h3 className="font-semibold text-sm">路线推荐</h3>
        </div>
        <div className="p-4 text-center">
          <div className="text-3xl mb-2">🎙️</div>
          <h3 className="font-semibold text-sm">语音交互</h3>
        </div>
      </div>
    </div>
  )
}
