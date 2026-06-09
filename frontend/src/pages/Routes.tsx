import { useState, useEffect } from "react"
import { useNavigate } from "react-router-dom"
import { api } from "@/lib/api"
import { FloatingTop, FloatingNav } from "@/components/FloatingBar"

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
    <div className="min-h-screen p-6">
      <h1 className="text-2xl font-bold mb-6">游览路线</h1>

      {allTags.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-6">
          {allTags.map((tag) => (
            <span
              key={tag}
              className={`inline-flex items-center rounded-full px-3 py-1 text-xs font-medium cursor-pointer transition-colors ${
                selectedTags.includes(tag)
                  ? "bg-primary text-primary-foreground"
                  : "bg-secondary text-secondary-foreground hover:bg-secondary/80"
              }`}
              onClick={() => toggleTag(tag)}
            >
              {tag}
            </span>
          ))}
          {selectedTags.length > 0 && (
            <button
              className="text-xs text-muted-foreground hover:text-foreground"
              onClick={() => setSelectedTags([])}
            >
              清除筛选
            </button>
          )}
        </div>
      )}

      <div className="grid gap-4 max-w-3xl">
        {filtered.map((route) => (
          <div
            key={route.route_id}
            className="rounded-xl border bg-card p-6 cursor-pointer hover:shadow-md transition-shadow"
            onClick={() => navigate(`/routes/${route.route_id}`)}
          >
            <div className="flex justify-between items-start">
              <div>
                <h3 className="text-lg font-semibold">{route.name}</h3>
                <p className="text-muted-foreground mt-1">{route.description}</p>
                <div className="flex gap-2 mt-2">
                  {(route.tags ?? []).map((t) => (
                    <span key={t} className="inline-flex items-center rounded-full bg-secondary px-2 py-0.5 text-xs text-secondary-foreground">
                      {t}
                    </span>
                  ))}
                </div>
              </div>
              <span className="text-sm text-muted-foreground whitespace-nowrap ml-4">
                {route.duration_hours} 小时
              </span>
            </div>
          </div>
        ))}
        {filtered.length === 0 && (
          <p className="text-muted-foreground text-center py-12">没有匹配的路线</p>
        )}
      </div>

      <FloatingTop />
      <FloatingNav />
    </div>
  )
}
