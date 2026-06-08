import { useState } from "react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"

const TABS = ["景点管理", "路线管理"] as const

const DEMO_ATTRACTIONS = [
  { id: "LS-001", name: "灵山大佛", tags: ["宗教", "地标"] },
  { id: "LS-002", name: "九龙灌浴", tags: ["宗教", "表演"] },
  { id: "LS-003", name: "梵宫", tags: ["宗教", "艺术"] },
  { id: "LS-004", name: "五印坛城", tags: ["宗教", "文化"] },
  { id: "LS-005", name: "拈花湾", tags: ["休闲", "禅意"] },
]

const DEMO_ROUTES = [
  { id: "R-001", name: "经典朝拜线", tags: ["宗教", "经典"], duration: "4h" },
  { id: "R-002", name: "文化深度游", tags: ["文化", "艺术"], duration: "6h" },
  { id: "R-003", name: "休闲亲子线", tags: ["休闲", "亲子"], duration: "5h" },
]

export default function Data() {
  const [tab, setTab] = useState<(typeof TABS)[number]>("景点管理")

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">数据管理</h1>
        <div className="flex gap-2">
          <Button variant="outline">导入数据</Button>
          <Button>新增{tab === "景点管理" ? "景点" : "路线"}</Button>
        </div>
      </div>

      <div className="flex gap-2">
        {TABS.map((t) => (
          <Button
            key={t}
            variant={tab === t ? "default" : "ghost"}
            onClick={() => setTab(t)}
          >
            {t}
          </Button>
        ))}
      </div>

      {tab === "景点管理" ? (
        <div className="grid gap-3">
          {DEMO_ATTRACTIONS.map((a) => (
            <Card key={a.id} className="p-4 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <span className="text-sm text-muted-foreground font-mono">{a.id}</span>
                <span className="font-medium">{a.name}</span>
                <div className="flex gap-1">
                  {a.tags.map((t) => <Badge key={t} variant="secondary">{t}</Badge>)}
                </div>
              </div>
              <div className="flex gap-2">
                <Button variant="ghost" size="sm">编辑</Button>
                <Button variant="ghost" size="sm">删除</Button>
              </div>
            </Card>
          ))}
        </div>
      ) : (
        <div className="grid gap-3">
          {DEMO_ROUTES.map((r) => (
            <Card key={r.id} className="p-4 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <span className="text-sm text-muted-foreground font-mono">{r.id}</span>
                <span className="font-medium">{r.name}</span>
                <div className="flex gap-1">
                  {r.tags.map((t) => <Badge key={t} variant="secondary">{t}</Badge>)}
                </div>
                <span className="text-sm text-muted-foreground">{r.duration}</span>
              </div>
              <div className="flex gap-2">
                <Button variant="ghost" size="sm">编辑</Button>
                <Button variant="ghost" size="sm">删除</Button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
