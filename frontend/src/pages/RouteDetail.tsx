import { useState, useEffect } from "react"
import { useParams, useNavigate } from "react-router-dom"
import { api } from "@/lib/api"
import { handleApiError } from "@/lib/error"
import type { RouteDetail, AttractionDetail } from "@/types"

export default function RouteDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [route, setRoute] = useState<RouteDetail | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!id) return
    api.get<RouteDetail>(`/routes/${id}`)
      .then((data) => setRoute(data))
      .catch((err) => handleApiError(err, "加载路线详情失败"))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <p className="text-center py-20 text-muted-foreground">加载中...</p>

  if (!route) {
    return (
      <div className="text-center py-20">
        <p className="text-muted-foreground">路线未找到</p>
        <button className="mt-4 text-sm text-primary hover:underline" onClick={() => navigate("/routes")}>
          返回路线列表
        </button>
      </div>
    )
  }

  return (
    <div className="min-h-screen p-6">
      <button className="text-sm text-muted-foreground hover:text-foreground mb-6" onClick={() => navigate(-1)}>
        ← 返回
      </button>

      <div className="max-w-3xl">
        <h1 className="text-2xl font-bold">{route.name}</h1>
        <p className="text-muted-foreground mt-2">{route.description}</p>
        <p className="text-sm text-muted-foreground mt-1">预计游览时长：{route.duration_hours}小时</p>
      </div>

      {route.attractions && route.attractions.length > 0 && (
        <div className="space-y-3 mt-8 max-w-3xl">
          <h2 className="text-lg font-semibold">包含景点</h2>
          {route.attractions.map((attraction: AttractionDetail, index) => (
            <div key={attraction.id} className="rounded-xl border bg-card p-4 flex items-center gap-4">
              <div className="w-8 h-8 rounded-full bg-primary text-primary-foreground flex items-center justify-center text-sm font-bold shrink-0">
                {index + 1}
              </div>
              <div>
                <p className="font-medium">{attraction.name}</p>
                {attraction.position && <p className="text-sm text-muted-foreground">{attraction.position}</p>}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
