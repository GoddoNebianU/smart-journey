import { useState, useEffect } from "react"
import { useNavigate } from "react-router-dom"
import { api } from "@/lib/api"
import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"

interface RouteItem {
  id: string
  name: string
  tags: string[]
  duration_hours: number
  description: string
}

const DEMO_ROUTES: RouteItem[] = [
  { id: "R-001", name: "经典朝拜线", tags: ["宗教", "经典"], duration_hours: 4, description: "涵盖大佛、九龙灌浴、梵宫等核心景点" },
  { id: "R-002", name: "文化深度游", tags: ["文化", "艺术", "深度"], duration_hours: 6, description: "深度体验灵山佛教文化" },
  { id: "R-003", name: "休闲亲子线", tags: ["休闲", "亲子", "夜景"], duration_hours: 5, description: "适合家庭出游，含拈花湾夜景" },
]

export default function Routes() {
  const navigate = useNavigate()
  const [selectedTags, setSelectedTags] = useState<string[]>([])
  const [routes] = useState<RouteItem[]>(DEMO_ROUTES)

  const allTags = [...new Set(routes.flatMap((r) => r.tags))]

  const filtered = selectedTags.length === 0
    ? routes
    : routes.filter((r) => r.tags.some((t) => selectedTags.includes(t)))

  const toggleTag = (tag: string) => {
    setSelectedTags((prev) =>
      prev.includes(tag) ? prev.filter((t) => t !== tag) : [...prev, tag]
    )
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">游览路线</h1>

      <div className="flex flex-wrap gap-2">
        {allTags.map((tag) => (
          <Badge
            key={tag}
            variant={selectedTags.includes(tag) ? "default" : "outline"}
            className="cursor-pointer"
            onClick={() => toggleTag(tag)}
          >
            {tag}
          </Badge>
        ))}
        {selectedTags.length > 0 && (
          <Button variant="ghost" size="sm" onClick={() => setSelectedTags([])}>
            清除筛选
          </Button>
        )}
      </div>

      <div className="grid gap-4">
        {filtered.map((route) => (
          <Card
            key={route.id}
            className="p-6 cursor-pointer hover:shadow-md transition-shadow"
            onClick={() => navigate(`/routes/${route.id}`)}
          >
            <div className="flex justify-between items-start">
              <div>
                <h3 className="text-lg font-semibold">{route.name}</h3>
                <p className="text-muted-foreground mt-1">{route.description}</p>
                <div className="flex gap-2 mt-2">
                  {route.tags.map((t) => (
                    <Badge key={t} variant="secondary">{t}</Badge>
                  ))}
                </div>
              </div>
              <span className="text-sm text-muted-foreground whitespace-nowrap">
                约{route.duration_hours}小时
              </span>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}
