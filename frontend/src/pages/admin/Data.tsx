import { useState, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { DataTable } from "@/components/admin/DataTable"
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from "@/components/ui/dialog"
import { api } from "@/lib/api"

interface Attraction {
  id: string
  name: string
  tags: string
  position: string
  description: string
  [key: string]: unknown
}

interface RouteItem {
  id: string
  name: string
  tags: string
  duration_hours: number
  description: string
  [key: string]: unknown
}

const ATTRACTION_COLS = [
  { key: "id" as const, header: "ID" },
  { key: "name" as const, header: "名称" },
  { key: "tags" as const, header: "标签", render: (row: Attraction) => {
    try {
      const tags = JSON.parse(row.tags || "[]")
      return <div className="flex gap-1">{tags.map((t: string) => <Badge key={t} variant="secondary">{t}</Badge>)}</div>
    } catch { return null }
  }},
]

const ROUTE_COLS = [
  { key: "id" as const, header: "ID" },
  { key: "name" as const, header: "名称" },
  { key: "tags" as const, header: "标签", render: (row: RouteItem) => {
    try {
      const tags = JSON.parse(row.tags || "[]")
      return <div className="flex gap-1">{tags.map((t: string) => <Badge key={t} variant="secondary">{t}</Badge>)}</div>
    } catch { return null }
  }},
  { key: "duration_hours" as const, header: "时长", render: (row: RouteItem) => `${row.duration_hours}h` },
]

const TABS = ["景点管理", "路线管理"] as const
const EMPTY_ATTRACTION = { id: "", name: "", tags: "", position: "", description: "" }
const EMPTY_ROUTE = { id: "", name: "", tags: "", duration_hours: 3, description: "" }

export default function Data() {
  const [tab, setTab] = useState<(typeof TABS)[number]>("景点管理")
  const [attractions, setAttractions] = useState<Attraction[]>([])
  const [routes, setRoutes] = useState<RouteItem[]>([])
  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingItem, setEditingItem] = useState<Attraction | RouteItem | null>(null)
  const [formData, setFormData] = useState<Record<string, string | number>>(EMPTY_ATTRACTION)

  const loadAttractions = () => {
    api.get<{attractions: Attraction[]}>("/admin/attractions").then((d) => setAttractions(d.attractions || [])).catch(() => {})
  }
  const loadRoutes = () => {
    api.get<{routes: RouteItem[]}>("/admin/routes").then((d) => setRoutes(d.routes || [])).catch(() => {})
  }

  useEffect(() => { loadAttractions(); loadRoutes() }, [])

  const openCreate = () => {
    setEditingItem(null)
    setFormData(tab === "景点管理" ? { ...EMPTY_ATTRACTION } : { ...EMPTY_ROUTE })
    setDialogOpen(true)
  }

  const openEdit = (item: Record<string, string | number>) => {
    setEditingItem(item as Attraction | RouteItem)
    setFormData({ ...item })
    setDialogOpen(true)
  }

  const handleSave = async () => {
    if (tab === "景点管理") {
      if (editingItem) {
        await api.put(`/admin/attractions/${editingItem.id}`, formData)
      } else {
        await api.post("/admin/attractions", formData)
      }
      loadAttractions()
    } else {
      if (editingItem) {
        await api.put(`/admin/routes/${editingItem.id}`, formData)
      } else {
        await api.post("/admin/routes", formData)
      }
      loadRoutes()
    }
    setDialogOpen(false)
  }

  const handleDelete = async (row: Attraction | RouteItem) => {
    if (tab === "景点管理") {
      await api.delete(`/admin/attractions/${row.id}`).catch(() => {})
      setAttractions((prev) => prev.filter((a) => a.id !== row.id))
    } else {
      await api.delete(`/admin/routes/${row.id}`).catch(() => {})
      setRoutes((prev) => prev.filter((r) => r.id !== row.id))
    }
  }

  const handleImport = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    const text = await file.text()
    try {
      const data = JSON.parse(text)
      if (tab === "景点管理") {
        await api.post("/admin/attractions/import", Array.isArray(data) ? data : [data])
        loadAttractions()
      } else {
        await api.post("/admin/routes/import", Array.isArray(data) ? data : [data])
        loadRoutes()
      }
    } catch { return }
    e.target.value = ""
  }

  const formFields = tab === "景点管理"
    ? [
        { key: "id", label: "ID" },
        { key: "name", label: "名称" },
        { key: "tags", label: "标签（JSON数组）" },
        { key: "position", label: "位置" },
        { key: "description", label: "描述" },
      ]
    : [
        { key: "id", label: "ID" },
        { key: "name", label: "名称" },
        { key: "tags", label: "标签（JSON数组）" },
        { key: "duration_hours", label: "时长（小时）", type: "number" },
        { key: "description", label: "描述" },
      ]

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">数据管理</h1>
        <div className="flex gap-2">
          <label className="cursor-pointer">
            <Button variant="outline" onClick={() => document.getElementById("data-import")?.click()}>
              导入{tab === "景点管理" ? "景点" : "路线"}
            </Button>
            <input id="data-import" type="file" className="hidden" accept=".json" onChange={handleImport} />
          </label>
          <Button onClick={openCreate}>新增{tab === "景点管理" ? "景点" : "路线"}</Button>
        </div>
      </div>

      <div className="flex gap-2">
        {TABS.map((t) => (
          <Button key={t} variant={tab === t ? "default" : "ghost"} onClick={() => setTab(t)}>
            {t}
          </Button>
        ))}
      </div>

      {tab === "景点管理" ? (
        <DataTable columns={ATTRACTION_COLS} data={attractions} onEdit={(row) => openEdit(row as unknown as Record<string, string | number>)} onDelete={handleDelete} />
      ) : (
        <DataTable columns={ROUTE_COLS} data={routes} onEdit={(row) => openEdit(row as unknown as Record<string, string | number>)} onDelete={handleDelete} />
      )}

      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>
              {editingItem ? "编辑" : "新增"}{tab === "景点管理" ? "景点" : "路线"}
            </DialogTitle>
          </DialogHeader>
          <div className="space-y-3">
            {formFields.map((field) => (
              <div key={field.key}>
                <label className="text-sm text-muted-foreground">{field.label}</label>
                <input
                  className="w-full mt-1 rounded-md border px-3 py-2 text-sm"
                  type={field.type || "text"}
                  value={formData[field.key] ?? ""}
                  onChange={(e) => setFormData({ ...formData, [field.key]: field.type === "number" ? parseFloat(e.target.value) : e.target.value })}
                  disabled={!!editingItem && field.key === "id"}
                />
              </div>
            ))}
          </div>
          <DialogFooter>
            <Button variant="ghost" onClick={() => setDialogOpen(false)}>取消</Button>
            <Button onClick={handleSave}>保存</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
