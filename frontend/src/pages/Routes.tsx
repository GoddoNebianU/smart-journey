import { useState, useEffect } from "react"
import { useNavigate } from "react-router-dom"
import { api } from "@/lib/api"
import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"

interface RouteItem {
  route_id: string
  name: string
  tags: string[]
  duration_hours: number
  description: string
  match_score?: number | null
  attractions?: Array<{ id: string; name: string; position: string | null; highlights: string | null }>
}

export default function Routes() {
  const navigate = useNavigate()
  const [routes, setRoutes] = useState<RouteItem[]>([])
  const [selectedTags, setSelectedTags] = useState<string[]>([])

  useEffect(() => {
    api.get<{routes: RouteItem[]}>("/routes").then((data) => {
      setRoutes(data.routes || [])
    }).catch(() => {})
  }, [])

  const allTags = [...new Set(routes.flatMap((r) => r.tags ?? []))]

  const filtered = selectedTags.length === 0
    ? routes
    : routes.filter((r) => (r.tags ?? []).some((t) => selectedTags.includes(t)))

  const toggleTag = (tag: string) => {
    setSelectedTags((prev) =>
      prev.includes(tag) ? prev.filter((t) => t !== tag) : [...prev, tag]
    )
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">游览路线</h1>

      {allTags.length > 0 && (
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
      )}

      <div className="grid gap-4">
        {filtered.map((route) => (
          <Card
            key={route.route_id}
            className="p-6 cursor-pointer hover:shadow-md transition-shadow"
            onClick={() => navigate(`/routes/${route.route_id}`)}
          >
            <div className="flex justify-between items-start">
              <div>
                <h3 className="text-lg font-semibold">{route.name}</h3>
                <p className="text-muted-foreground mt-1">{route.description}</p>
                <div className="flex gap-2 mt-2">
                  {(route.tags ?? []).map((t) => (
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
        {routes.length === 0 && (
          <p className="text-center text-muted-foreground py-8">暂无路线数据</p>
        )}
      </div>
    </div>
  )
}
