import { useState, useEffect } from "react"
import { Card, Button, Form, Input, Select, Slider, Upload, Typography, Space, message } from "antd"
import { UploadOutlined } from "@ant-design/icons"
import { api } from "@/lib/api"
import { useAdminStore } from "@/stores/admin"
import { useScenicAreaStore } from "@/stores/scenicArea"

interface AvatarConfig {
  id: string
  name: string
  voice_id: string
  voice_speed: number
  is_active: boolean
  avatar_url: string
}

const VOICES = ["alex", "anna", "bella", "benjamin", "charles", "claire", "david", "diana"]

export default function Settings() {
  const [config, setConfig] = useState<AvatarConfig | null>(null)
  const [editing, setEditing] = useState(false)
  const [form] = Form.useForm()
  const { apiKey } = useAdminStore()

  useEffect(() => {
    api.get<AvatarConfig>("/admin/avatar").then((data) => {
      setConfig(data)
      if (data) {
        form.setFieldsValue({
          name: data.name || "",
          voice_id: data.voice_id || "bella",
          voice_speed: data.voice_speed || 1.0,
        })
      }
    }).catch(() => {})
  }, [form])

  const handleSave = async () => {
    const values = await form.validateFields()
    try {
      await api.put("/admin/avatar", values)
      const updated = await api.get<AvatarConfig>("/admin/avatar")
      setConfig(updated)
      setEditing(false)
      message.success("保存成功")
    } catch {
      message.error("保存失败")
    }
  }

  const handleImageUpload = async (file: File) => {
    const formData = new FormData()
    formData.append("image", file)
    const { scenicAreaId } = useScenicAreaStore.getState()
    const areaParam = scenicAreaId ? `?scenic_area_id=${encodeURIComponent(scenicAreaId)}` : ""
    try {
      await fetch(`${import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api"}/admin/avatar/image${areaParam}`, {
        method: "POST",
        headers: { Authorization: `Bearer ${apiKey || ""}` },
        body: formData,
      })
      const updated = await api.get<AvatarConfig>("/admin/avatar")
      setConfig(updated)
      message.success("形象图片上传成功")
    } catch {
      message.error("上传失败")
    }
    return false
  }

  return (
    <div>
      <Typography.Title level={3} style={{ marginBottom: 24 }}>系统设置</Typography.Title>

      <Card title="数字人配置" style={{ marginBottom: 16 }}>
        {editing ? (
          <Form form={form} layout="vertical" style={{ maxWidth: 500 }}>
            <Form.Item label="名称" name="name" rules={[{ required: true, message: "请输入名称" }]}>
              <Input />
            </Form.Item>
            <Form.Item label="语音" name="voice_id">
              <Select options={VOICES.map((v) => ({ label: v, value: v }))} />
            </Form.Item>
            <Form.Item label="语速" name="voice_speed">
              <Slider min={0.5} max={2.0} step={0.1} />
            </Form.Item>
            <Space>
              <Button type="primary" onClick={handleSave}>保存</Button>
              <Button onClick={() => setEditing(false)}>取消</Button>
            </Space>
          </Form>
        ) : (
          <>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
              <div>
                <Typography.Text type="secondary">名称</Typography.Text>
                <p>{config?.name || "—"}</p>
              </div>
              <div>
                <Typography.Text type="secondary">语音</Typography.Text>
                <p>{config?.voice_id || "—"}</p>
              </div>
              <div>
                <Typography.Text type="secondary">语速</Typography.Text>
                <p>{config?.voice_speed ? `${config.voice_speed}x` : "—"}</p>
              </div>
              <div>
                <Typography.Text type="secondary">状态</Typography.Text>
                <p style={{ color: config?.is_active ? "#52c41a" : undefined }}>
                  {config?.is_active ? "已激活" : "未激活"}
                </p>
              </div>
            </div>
            <Space style={{ marginTop: 16 }}>
              <Button onClick={() => setEditing(true)}>修改配置</Button>
              <Upload
                showUploadList={false}
                beforeUpload={handleImageUpload}
                accept="image/*"
              >
                <Button icon={<UploadOutlined />}>上传形象图片</Button>
              </Upload>
            </Space>
          </>
        )}
      </Card>

      <Card title="API 密钥">
        <Typography.Text type="secondary">管理后台访问密钥，用于鉴权管理端接口。</Typography.Text>
        <div style={{ marginTop: 8, display: "flex", gap: 8, alignItems: "center" }}>
          <code style={{ padding: "4px 12px", background: "#f5f5f5", borderRadius: 4, fontSize: 13 }}>
            {apiKey ? "••••••••" : "未设置"}
          </code>
          <Typography.Text type="secondary" style={{ fontSize: 12 }}>
            在环境变量 ADMIN_API_KEY 中配置
          </Typography.Text>
        </div>
      </Card>
    </div>
  )
}
