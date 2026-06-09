import { useState, useEffect } from "react"
import { Card, Button, Tag, Table, Upload, message, Typography } from "antd"
import { UploadOutlined, DeleteOutlined } from "@ant-design/icons"
import type { UploadProps } from "antd"
import type { ColumnsType } from "antd/es/table"
import { api } from "@/lib/api"
import { useAdminStore } from "@/stores/admin"
import { useScenicAreaStore } from "@/stores/scenicArea"

interface DocItem {
  id: string
  filename: string
  status: string
  chunk_count: number
  created_at: string
}

const columns: ColumnsType<DocItem> = [
  { title: "文件名", dataIndex: "filename", key: "filename" },
  { title: "分块数", dataIndex: "chunk_count", key: "chunk_count" },
  {
    title: "状态", dataIndex: "status", key: "status",
    render: (status: string) => (
      <Tag color={status === "ready" ? "success" : status === "processing" ? "processing" : "error"}>
        {status === "ready" ? "已就绪" : status === "processing" ? "处理中" : "错误"}
      </Tag>
    ),
  },
  { title: "上传时间", dataIndex: "created_at", key: "created_at" },
]

export default function Knowledge() {
  const [docs, setDocs] = useState<DocItem[]>([])
  const [uploading, setUploading] = useState(false)

  const loadDocs = () => {
    api.get<{ docs: DocItem[] }>("/admin/knowledge").then((data) => {
      setDocs(data.docs || [])
    }).catch(() => {})
  }

  useEffect(() => { loadDocs() }, [])

  const handleUpload: UploadProps["customRequest"] = async (options) => {
    const { file, onSuccess, onError } = options
    setUploading(true)
    const formData = new FormData()
    formData.append("file", file as Blob)
    try {
      const { apiKey } = useAdminStore.getState()
      const { scenicAreaId } = useScenicAreaStore.getState()
      const areaParam = scenicAreaId ? `?scenic_area_id=${encodeURIComponent(scenicAreaId)}` : ""
      await fetch(`${import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api"}/admin/knowledge${areaParam}`, {
        method: "POST",
        headers: { Authorization: `Bearer ${apiKey || ""}` },
        body: formData,
      })
      message.success("上传成功")
      loadDocs()
      onSuccess?.(null)
    } catch {
      message.error("上传失败")
      onError?.(new Error("Upload failed"))
    }
    setUploading(false)
  }

  const handleDelete = async (doc: DocItem) => {
    try {
      await api.delete(`/admin/knowledge/${doc.id}`)
      message.success("删除成功")
      loadDocs()
    } catch {
      message.error("删除失败")
    }
  }

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24 }}>
        <Typography.Title level={3} style={{ margin: 0 }}>知识库管理</Typography.Title>
        <Upload
          customRequest={handleUpload}
          showUploadList={false}
          accept=".docx,.pdf,.txt,.md"
        >
          <Button type="primary" icon={<UploadOutlined />} loading={uploading}>
            上传文档
          </Button>
        </Upload>
      </div>

      {docs.length > 0 ? (
        <Table
          columns={[
            ...columns,
            {
              title: "操作",
              key: "action",
              render: (_, record) => (
                <Button type="link" danger icon={<DeleteOutlined />} onClick={() => handleDelete(record)}>
                  删除
                </Button>
              ),
            },
          ]}
          dataSource={docs}
          rowKey="id"
          pagination={false}
        />
      ) : (
        <Card>
          <div style={{ textAlign: "center", padding: 32, color: "#999" }}>
            暂无文档，点击"上传文档"添加知识库文件
          </div>
        </Card>
      )}
    </div>
  )
}
