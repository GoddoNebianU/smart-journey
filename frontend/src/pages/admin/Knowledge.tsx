import { useState } from "react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"

interface DocItem {
  id: string
  filename: string
  status: "ready" | "processing" | "error"
  chunk_count: number
  created_at: string
}

const DEMO_DOCS: DocItem[] = [
  { id: "1", filename: "灵山胜境游览指南.docx", status: "ready", chunk_count: 24, created_at: "2025-01-01" },
  { id: "2", filename: "景点介绍汇总.pdf", status: "ready", chunk_count: 18, created_at: "2025-01-02" },
]

export default function Knowledge() {
  const [docs] = useState<DocItem[]>(DEMO_DOCS)

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">知识库管理</h1>
        <Button>上传文档</Button>
      </div>

      <div className="grid gap-4">
        {docs.map((doc) => (
          <Card key={doc.id} className="p-4 flex items-center justify-between">
            <div className="flex items-center gap-4">
              <span className="text-2xl">📄</span>
              <div>
                <p className="font-medium">{doc.filename}</p>
                <p className="text-sm text-muted-foreground">
                  {doc.chunk_count} 个分块 · {doc.created_at}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <Badge variant={doc.status === "ready" ? "default" : "secondary"}>
                {doc.status === "ready" ? "已就绪" : doc.status === "processing" ? "处理中" : "错误"}
              </Badge>
              <Button variant="ghost" size="sm">删除</Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}
