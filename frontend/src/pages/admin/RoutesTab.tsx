import { useState, useEffect, useCallback } from "react"
import { Table, Button, Tag, Modal, Form, Input, InputNumber, Space, message } from "antd"
import { PlusOutlined, UploadOutlined } from "@ant-design/icons"
import type { ColumnsType } from "antd/es/table"
import { api } from "@/lib/api"
import { handleApiError } from "@/lib/error"
import { useAdminStore } from "@/stores/admin"
import type { RouteAdminItem } from "@/types"

const ROUTE_COLS: ColumnsType<RouteAdminItem> = [
  { title: "ID", dataIndex: "id", key: "id" },
  { title: "名称", dataIndex: "name", key: "name" },
  {
    title: "标签", dataIndex: "tags", key: "tags",
    render: (tags: string[]) => (
      <Space wrap>{(tags ?? []).map((t: string) => <Tag key={t}>{t}</Tag>)}</Space>
    ),
  },
  { title: "时长", dataIndex: "duration_hours", key: "duration_hours", render: (v: number) => `${v}h` },
]

export function RoutesTab() {
  const [routes, setRoutes] = useState<RouteAdminItem[]>([])
  const [modalOpen, setModalOpen] = useState(false)
  const [editingItem, setEditingItem] = useState<RouteAdminItem | null>(null)
  const [form] = Form.useForm()
  const scenicAreaId = useAdminStore((s) => s.scenicAreaId)

  const loadRoutes = useCallback(() => {
    if (!scenicAreaId) return
    api.get<{ routes: RouteAdminItem[] }>("/admin/routes")
      .then((d) => setRoutes(d.routes || []))
      .catch((err) => handleApiError(err, "加载路线列表失败"))
  }, [scenicAreaId])

  useEffect(() => {
    loadRoutes()
  }, [loadRoutes])

  const openCreate = () => {
    setEditingItem(null)
    form.resetFields()
    setModalOpen(true)
  }

  const openEdit = (item: RouteAdminItem) => {
    setEditingItem(item)
    form.setFieldsValue(item)
    setModalOpen(true)
  }

  const handleSave = async () => {
    const values = await form.validateFields()
    try {
      if (editingItem) {
        await api.put(`/admin/routes/${editingItem.id}`, values)
      } else {
        await api.post("/admin/routes", values)
      }
      loadRoutes()
      message.success("保存成功")
      setModalOpen(false)
    } catch {
      message.error("保存失败")
    }
  }

  const handleDelete = async (row: RouteAdminItem) => {
    try {
      await api.delete(`/admin/routes/${row.id}`)
      setRoutes((prev) => prev.filter((r) => r.id !== row.id))
      message.success("删除成功")
    } catch {
      message.error("删除失败")
    }
  }

  const handleImport = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    const text = await file.text()
    try {
      const data = JSON.parse(text)
      await api.post("/admin/routes/import", Array.isArray(data) ? data : [data])
      loadRoutes()
      message.success("导入成功")
    } catch {
      message.error("导入失败")
    }
    e.target.value = ""
  }

  const actionColumn: ColumnsType<RouteAdminItem>[number] = {
    title: "操作",
    key: "action",
    render: (_: unknown, record: RouteAdminItem) => (
      <Space>
        <Button type="link" onClick={() => openEdit(record)}>编辑</Button>
        <Button type="link" danger onClick={() => handleDelete(record)}>删除</Button>
      </Space>
    ),
  }

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "flex-end", alignItems: "center", marginBottom: 16 }}>
        <Space>
          <label>
            <Button onClick={() => document.getElementById("data-import")?.click()}>
              <UploadOutlined /> 导入路线
            </Button>
            <input id="data-import" type="file" accept=".json" style={{ display: "none" }} onChange={handleImport} />
          </label>
          <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>
            新增路线
          </Button>
        </Space>
      </div>

      <Table columns={[...ROUTE_COLS, actionColumn]} dataSource={routes} rowKey="id" pagination={false} />

      <Modal
        title={`${editingItem ? "编辑" : "新增"}路线`}
        open={modalOpen}
        onOk={handleSave}
        onCancel={() => setModalOpen(false)}
      >
        <Form form={form} layout="vertical">
          <Form.Item label="ID" name="id" rules={[{ required: true, message: "请输入ID" }]}>
            <Input disabled={!!editingItem} />
          </Form.Item>
          <Form.Item label="名称" name="name" rules={[{ required: true, message: "请输入名称" }]}>
            <Input />
          </Form.Item>
          <Form.Item label="标签（JSON数组）" name="tags">
            <Input />
          </Form.Item>
          <Form.Item label="时长（小时）" name="duration_hours" initialValue={3}>
            <InputNumber min={0.5} max={24} style={{ width: "100%" }} />
          </Form.Item>
          <Form.Item label="描述" name="description">
            <Input.TextArea />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
