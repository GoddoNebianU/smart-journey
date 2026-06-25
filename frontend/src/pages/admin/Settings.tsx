import { useState, useEffect } from "react"
import { Card, Button, Form, Input, Select, Slider, Typography, Space, message } from "antd"
import { api } from "@/lib/api"
import { handleApiError } from "@/lib/error"
import { useAdminStore } from "@/stores/admin"
import type { AvatarConfig, AvatarInfo, AvatarListResponse } from "@/types"

const VOICES = ["Cherry", "Ethan", "Katerina", "Neil"]

export default function Settings() {
  const [config, setConfig] = useState<AvatarConfig | null>(null)
  const [avatars, setAvatars] = useState<AvatarInfo[]>([])
  const [editing, setEditing] = useState(false)
  const [form] = Form.useForm()
  const apiKey = useAdminStore((s) => s.apiKey)

  useEffect(() => {
    api.get<AvatarListResponse>("/admin/avatar/avatars")
      .then((data) => setAvatars(data.avatars))
      .catch(() => setAvatars([]))
    api.get<AvatarConfig>("/admin/avatar").then((data) => {
      setConfig(data)
      if (data) {
        form.setFieldsValue({
          name: data.name || "",
          avatar_id: data.avatar_id || undefined,
          voice_id: data.voice_id || "Cherry",
          voice_speed: data.voice_speed || 1.0,
        })
      }
    }).catch((err) => handleApiError(err, "加载数字人配置失败"))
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

  const avatarDisplayName = avatars.find((a) => a.avatar_id === config?.avatar_id)?.name || config?.avatar_id || "—"

  return (
    <div>
      <Typography.Title level={3} style={{ marginBottom: 24 }}>系统设置</Typography.Title>

      <Card title="数字人配置" style={{ marginBottom: 16 }}>
        {editing ? (
          <Form form={form} layout="vertical" style={{ maxWidth: 500 }}>
            <Form.Item label="名称" name="name" rules={[{ required: true, message: "请输入名称" }]}>
              <Input />
            </Form.Item>
            <Form.Item label="形象" name="avatar_id">
              <Select
                allowClear
                placeholder="选择数字人形象"
                options={avatars.map((a) => ({ label: a.name, value: a.avatar_id }))}
              />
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
                <Typography.Text type="secondary">形象</Typography.Text>
                <p>{avatarDisplayName}</p>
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
