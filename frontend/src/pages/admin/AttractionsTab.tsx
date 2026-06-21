import { useState, useEffect, useCallback } from "react"
import { Table, Button, Tag, Modal, Form, Input, Space, message } from "antd"
import { PlusOutlined, UploadOutlined } from "@ant-design/icons"
import type { ColumnsType } from "antd/es/table"
import { api } from "@/lib/api"
import { handleApiError } from "@/lib/error"
import { useAdminStore } from "@/stores/admin"
import type { Attraction } from "@/types"

const ATTRACTION_COLS: ColumnsType<Attraction> = [
  { title: "ID", dataIndex: "id", key: "id" },
  { title: "名称", dataIndex: "name", key: "name" },
  {
    title: "标签", dataIndex: "tags", key: "tags",
    render: (tags: string[]) => (
      <Space wrap>{(tags ?? []).map((t: string) => <Tag key={t}>{t}</Tag>)}</Space>
    ),
  },
]

export function AttractionsTab() {
  const [attractions, setAttractions] = useState<Attraction[]>([])
  const [modalOpen, setModalOpen] = useState(false)
  const [editingItem, setEditingItem] = useState<Attraction | null>(null)
  const [form] = Form.useForm()
  const scenicAreaId = useAdminStore((s) => s.scenicAreaId)

  const loadAttractions = useCallback(() => {
    if (!scenicAreaId) return
    api.get<{ attractions: Attraction[] }>("/admin/attractions")
      .then((d) => setAttractions(d.attractions || []))
      .catch((err) => handleApiError(err, "加载景点列表失败"))
  }, [scenicAreaId])

  useEffect(() => {
    loadAttractions()
  }, [loadAttractions])

  const openCreate = () => {
    setEditingItem(null)
    form.resetFields()
    setModalOpen(true)
  }

  const openEdit = (item: Attraction) => {
    setEditingItem(item)
    form.setFieldsValue(item)
    setModalOpen(true)
  }

  const handleSave = async () => {
    const values = await form.validateFields()
    try {
      if (editingItem) {
        await api.put(`/admin/attractions/${editingItem.id}`, values)
      } else {
        await api.post("/admin/attractions", values)
      }
      loadAttractions()
      message.success("保存成功")
      setModalOpen(false)
    } catch {
      message.error("保存失败")
    }
  }

  const handleDelete = async (row: Attraction) => {
    try {
      await api.delete(`/admin/attractions/${row.id}`)
      setAttractions((prev) => prev.filter((a) => a.id !== row.id))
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
      await api.post("/admin/attractions/import", Array.isArray(data) ? data : [data])
      loadAttractions()
      message.success("导入成功")
    } catch {
      message.error("导入失败")
    }
    e.target.value = ""
  }

  const actionColumn: ColumnsType<Attraction>[number] = {
    title: "操作",
    key: "action",
    render: (_: unknown, record: Attraction) => (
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
              <UploadOutlined /> 导入景点
            </Button>
            <input id="data-import" type="file" accept=".json" style={{ display: "none" }} onChange={handleImport} />
          </label>
          <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>
            新增景点
          </Button>
        </Space>
      </div>

      <Table columns={[...ATTRACTION_COLS, actionColumn]} dataSource={attractions} rowKey="id" pagination={false} />

      <Modal
        title={`${editingItem ? "编辑" : "新增"}景点`}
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
          <Form.Item label="位置" name="position">
            <Input />
          </Form.Item>
          <Form.Item label="描述" name="description">
            <Input.TextArea />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
