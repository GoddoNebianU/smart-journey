import { useParams, useNavigate } from "react-router-dom"
import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"

interface Attraction {
  id: string
  name: string
  sort_order: number
}

const DEMO: Record<string, { name: string; description: string; duration: number; attractions: Attraction[] }> = {
  "R-001": {
    name: "经典朝拜线",
    description: "灵山经典朝拜路线，涵盖大佛、九龙灌浴、梵宫等核心景点。",
    duration: 4,
    attractions: [
      { id: "LS-001", name: "灵山大佛", sort_order: 0 },
      { id: "LS-002", name: "九龙灌浴", sort_order: 1 },
      { id: "LS-003", name: "梵宫", sort_order: 2 },
      { id: "LS-007", name: "天下第一掌", sort_order: 3 },
    ],
  },
}

export default function RouteDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const route = DEMO[id || ""]

  if (!route) {
    return (
      <div className="text-center py-20">
        <p className="text-muted-foreground">路线未找到</p>
        <Button variant="outline" className="mt-4" onClick={() => navigate("/routes")}>
          返回路线列表
        </Button>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <Button variant="ghost" onClick={() => navigate("/routes")}>
        ← 返回路线列表
      </Button>

      <div>
        <h1 className="text-2xl font-bold">{route.name}</h1>
        <p className="text-muted-foreground mt-2">{route.description}</p>
        <p className="text-sm text-muted-foreground mt-1">预计游览时长：{route.duration}小时</p>
      </div>

      <div className="space-y-3">
        <h2 className="text-lg font-semibold">景点顺序</h2>
        {route.attractions
          .sort((a, b) => a.sort_order - b.sort_order)
          .map((attraction, index) => (
            <Card key={attraction.id} className="p-4 flex items-center gap-4">
              <div className="w-8 h-8 rounded-full bg-primary text-primary-foreground flex items-center justify-center text-sm font-bold">
                {index + 1}
              </div>
              <div>
                <p className="font-medium">{attraction.name}</p>
                <p className="text-sm text-muted-foreground">{attraction.id}</p>
              </div>
            </Card>
          ))}
      </div>
    </div>
  )
}
