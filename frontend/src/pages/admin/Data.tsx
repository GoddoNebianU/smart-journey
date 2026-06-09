import { useState, useEffect } from "react"
import { Table, Button, Tag, Modal, Form, Input, InputNumber, Tabs, Space, message, Typography } from "antd"
import { PlusOutlined, UploadOutlined } from "@ant-design/icons"
import type { ColumnsType } from "antd/es/table"
import { api } from "@/lib/api"
import { useAdminStore } from "@/stores/admin"

interface Attraction {
  id: string
  name: string
  tags: string
  position: string
  description: string
}

interface RouteItem {
  id: string
  name: string
  tags: string
  duration_hours: number
  description: string
}

const ATTRACTION_COLS: ColumnsType<Attraction> = [
  { title: "ID", dataIndex: "id", key: "id" },
  { title: "名称", dataIndex: "name", key: "name" },
  {
    title: "标签", dataIndex: "tags", key: "tags",
    render: (tags: string) => {
      try {
        const parsed = JSON.parse(tags || "[]")
        return <Space wrap>{parsed.map((t: string) => <Tag key={t}>{t}</Tag>)}</Space>
      } catch { return null }
    },
  },
]

const ROUTE_COLS: ColumnsType<RouteItem> = [
  { title: "ID", dataIndex: "id", key: "id" },
  { title: "名称", dataIndex: "name", key: "name" },
  {
    title: "标签", dataIndex: "tags", key: "tags",
    render: (tags: string) => {
      try {
        const parsed = JSON.parse(tags || "[]")
        return <Space wrap>{parsed.map((t: string) => <Tag key={t}>{t}</Tag>)}</Space>
      } catch { return null }
    },
  },
  { title: "时长", dataIndex: "duration_hours", key: "duration_hours", render: (v: number) => `${v}h` },
]

export default function Data() {
  const [tab, setTab] = useState("attractions")
  const [attractions, setAttractions] = useState<Attraction[]>([])
  const [routes, setRoutes] = useState<RouteItem[]>([])
  const [modalOpen, setModalOpen] = useState(false)
  const [editingItem, setEditingItem] = useState<Attraction | RouteItem | null>(null)
  const [form] = Form.useForm()
  const scenicAreaId = useAdminStore((s) => s.scenicAreaId)

  const isAttraction = tab === "attractions"

  const loadAttractions = () => {
    if (!scenicAreaId) return
    api.get<{ attractions: Attraction[] }>("/admin/attractions").then((d) => setAttractions(d.attractions || [])).catch(() => {})
  }
  const loadRoutes = () => {
    if (!scenicAreaId) return
    api.get<{ routes: RouteItem[] }>("/admin/routes").then((d) => setRoutes(d.routes || [])).catch(() => {})
  }

  useEffect(() => { loadAttractions(); loadRoutes() }, [scenicAreaId])

  const openCreate = () => {
    setEditingItem(null)
    form.resetFields()
    setModalOpen(true)
  }

  const openEdit = (item: Attraction | RouteItem) => {
    setEditingItem(item)
    form.setFieldsValue(item)
    setModalOpen(true)
  }

  const handleSave = async () => {
    const values = await form.validateFields()
    try {
      if (isAttraction) {
        if (editingItem) {
          await api.put(`/admin/attractions/${editingItem.id}`, values)
        } else {
          await api.post("/admin/attractions", values)
        }
        loadAttractions()
      } else {
        if (editingItem) {
          await api.put(`/admin/routes/${editingItem.id}`, values)
        } else {
          await api.post("/admin/routes", values)
        }
        loadRoutes()
      }
      message.success("保存成功")
      setModalOpen(false)
    } catch {
      message.error("保存失败")
    }
  }

  const handleDelete = async (row: Attraction | RouteItem) => {
    try {
      if (isAttraction) {
        await api.delete(`/admin/attractions/${row.id}`)
        setAttractions((prev) => prev.filter((a) => a.id !== row.id))
      } else {
        await api.delete(`/admin/routes/${row.id}`)
        setRoutes((prev) => prev.filter((r) => r.id !== row.id))
      }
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
      if (isAttraction) {
        await api.post("/admin/attractions/import", Array.isArray(data) ? data : [data])
        loadAttractions()
      } else {
        await api.post("/admin/routes/import", Array.isArray(data) ? data : [data])
        loadRoutes()
      }
      message.success("导入成功")
    } catch {
      message.error("导入失败")
    }
    e.target.value = ""
  }

  const actionColumn = {
    title: "操作",
    key: "action",
    render: (_: unknown, record: Attraction | RouteItem) => (
      <Space>
        <Button type="link" onClick={() => openEdit(record)}>编辑</Button>
        <Button type="link" danger onClick={() => handleDelete(record)}>删除</Button>
      </Space>
    ),
  }

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <Typography.Title level={3} style={{ margin: 0 }}>数据管理</Typography.Title>
        <Space>
          <label>
            <Button onClick={() => document.getElementById("data-import")?.click()}>
              <UploadOutlined /> 导入{isAttraction ? "景点" : "路线"}
            </Button>
            <input id="data-import" type="file" accept=".json" style={{ display: "none" }} onChange={handleImport} />
          </label>
          <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>
            新增{isAttraction ? "景点" : "路线"}
          </Button>
        </Space>
      </div>

      <Tabs
        activeKey={tab}
        onChange={setTab}
        items={[
          { key: "attractions", label: "景点管理" },
          { key: "routes", label: "路线管理" },
        ]}
      />

      {isAttraction ? (
        <Table columns={[...ATTRACTION_COLS, actionColumn]} dataSource={attractions} rowKey="id" pagination={false} />
      ) : (
        <Table columns={[...ROUTE_COLS, actionColumn]} dataSource={routes} rowKey="id" pagination={false} />
      )}

      <Modal
        title={`${editingItem ? "编辑" : "新增"}${isAttraction ? "景点" : "路线"}`}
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
          {isAttraction ? (
            <>
              <Form.Item label="位置" name="position">
                <Input />
              </Form.Item>
              <Form.Item label="描述" name="description">
                <Input.TextArea />
              </Form.Item>
            </>
          ) : (
            <>
              <Form.Item label="时长（小时）" name="duration_hours" initialValue={3}>
                <InputNumber min={0.5} max={24} style={{ width: "100%" }} />
              </Form.Item>
              <Form.Item label="描述" name="description">
                <Input.TextArea />
              </Form.Item>
            </>
          )}
        </Form>
      </Modal>
    </div>
  )
}
