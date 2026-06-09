import { useState, useEffect } from "react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { DataTable } from "@/components/admin/DataTable"
import { api } from "@/lib/api"
import { useAdminStore } from "@/stores/admin"
import { useScenicAreaStore } from "@/stores/scenicArea"

interface DocItem {
  id: string
  filename: string
  status: string
  chunk_count: number
  created_at: string
  [key: string]: unknown
}

const DOC_COLUMNS = [
  { key: "filename" as const, header: "文件名" },
  { key: "chunk_count" as const, header: "分块数" },
  { key: "status" as const, header: "状态", render: (row: DocItem) => (
    <Badge variant={row.status === "ready" ? "default" : "secondary"}>
      {row.status === "ready" ? "已就绪" : row.status === "processing" ? "处理中" : "错误"}
    </Badge>
  )},
  { key: "created_at" as const, header: "上传时间" },
]

export default function Knowledge() {
  const [docs, setDocs] = useState<DocItem[]>([])
  const [uploading, setUploading] = useState(false)

  const loadDocs = () => {
    api.get<{docs: DocItem[]}>("/admin/knowledge").then((data) => {
      setDocs(data.docs || [])
    }).catch(() => {})
  }

  useEffect(() => { loadDocs() }, [])

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    const formData = new FormData()
    formData.append("file", file)
    try {
      const { apiKey } = useAdminStore.getState()
      const { scenicAreaId } = useScenicAreaStore.getState()
      const areaParam = scenicAreaId ? `?scenic_area_id=${encodeURIComponent(scenicAreaId)}` : ""
      await fetch(`${import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api"}/admin/knowledge${areaParam}`, {
        method: "POST",
        headers: { Authorization: `Bearer ${apiKey || ""}` },
        body: formData,
      })
      loadDocs()
    } catch { setUploading(false) }
    setUploading(false)
    e.target.value = ""
  }

  const handleDelete = async (doc: DocItem) => {
    await api.delete(`/admin/knowledge/${doc.id}`).catch(() => {})
    loadDocs()
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">知识库管理</h1>
        <label className="cursor-pointer">
          <Button disabled={uploading} onClick={() => document.getElementById("file-upload")?.click()}>
            {uploading ? "上传中..." : "上传文档"}
          </Button>
          <input id="file-upload" type="file" className="hidden" accept=".docx,.pdf,.txt,.md" onChange={handleUpload} />
        </label>
      </div>

      {docs.length > 0 ? (
        <DataTable columns={DOC_COLUMNS} data={docs} onDelete={handleDelete} />
      ) : (
        <Card className="p-8 text-center text-muted-foreground">
          暂无文档，点击"上传文档"添加知识库文件
        </Card>
      )}
    </div>
  )
}
