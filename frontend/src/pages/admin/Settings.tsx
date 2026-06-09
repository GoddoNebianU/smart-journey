import { useState, useEffect } from "react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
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
  const [form, setForm] = useState({ name: "", voice_id: "bella", voice_speed: 1.0 })
  const { apiKey } = useAdminStore()

  useEffect(() => {
    api.get<AvatarConfig>("/admin/avatar").then((data) => {
      setConfig(data)
      if (data) {
        setForm({ name: data.name || "", voice_id: data.voice_id || "bella", voice_speed: data.voice_speed || 1.0 })
      }
    }).catch(() => {})
  }, [])

  const handleSave = async () => {
    await api.put("/admin/avatar", form)
    const updated = await api.get<AvatarConfig>("/admin/avatar")
    setConfig(updated)
    setEditing(false)
  }

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    const formData = new FormData()
    formData.append("image", file)
    const { scenicAreaId } = useScenicAreaStore.getState()
    const areaParam = scenicAreaId ? `?scenic_area_id=${encodeURIComponent(scenicAreaId)}` : ""
    await fetch(`${import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api"}/admin/avatar/image${areaParam}`, {
      method: "POST",
      headers: { Authorization: `Bearer ${apiKey || ""}` },
      body: formData,
    }).catch(() => {})
    const updated = await api.get<AvatarConfig>("/admin/avatar")
    setConfig(updated)
    e.target.value = ""
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">系统设置</h1>

      <Card className="p-6">
        <h3 className="font-semibold mb-4">数字人配置</h3>

        {editing ? (
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-sm text-muted-foreground">名称</label>
              <input
                className="w-full mt-1 rounded-md border px-3 py-2 text-sm"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </div>
            <div>
              <label className="text-sm text-muted-foreground">语音</label>
              <select
                className="w-full mt-1 rounded-md border px-3 py-2 text-sm"
                value={form.voice_id}
                onChange={(e) => setForm({ ...form, voice_id: e.target.value })}
              >
                {VOICES.map((v) => <option key={v} value={v}>{v}</option>)}
              </select>
            </div>
            <div>
              <label className="text-sm text-muted-foreground">语速</label>
              <input
                type="number"
                step="0.1"
                min="0.5"
                max="2.0"
                className="w-full mt-1 rounded-md border px-3 py-2 text-sm"
                value={form.voice_speed}
                onChange={(e) => setForm({ ...form, voice_speed: parseFloat(e.target.value) })}
              />
            </div>
            <div className="flex items-end gap-2">
              <Button onClick={handleSave}>保存</Button>
              <Button variant="ghost" onClick={() => setEditing(false)}>取消</Button>
            </div>
          </div>
        ) : (
          <>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-muted-foreground">名称</p>
                <p>{config?.name || "—"}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">语音</p>
                <p>{config?.voice_id || "—"}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">语速</p>
                <p>{config?.voice_speed ? `${config.voice_speed}x` : "—"}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">状态</p>
                <p className={config?.is_active ? "text-green-500" : "text-muted-foreground"}>
                  {config?.is_active ? "已激活" : "未激活"}
                </p>
              </div>
            </div>
            <div className="mt-4 flex gap-2">
              <Button variant="outline" onClick={() => setEditing(true)}>修改配置</Button>
              <label className="cursor-pointer">
                <Button variant="outline" onClick={() => document.getElementById("avatar-upload")?.click()}>
                  上传形象图片
                </Button>
                <input id="avatar-upload" type="file" className="hidden" accept="image/*" onChange={handleImageUpload} />
              </label>
            </div>
          </>
        )}
      </Card>

      <Card className="p-6">
        <h3 className="font-semibold mb-4">API 密钥</h3>
        <p className="text-sm text-muted-foreground">管理后台访问密钥，用于鉴权管理端接口。</p>
        <div className="mt-2 flex gap-2 items-center">
          <code className="px-3 py-1 bg-muted rounded text-sm">{apiKey ? "••••••••" : "未设置"}</code>
          <span className="text-xs text-muted-foreground">在环境变量 ADMIN_API_KEY 中配置</span>
        </div>
      </Card>
    </div>
  )
}
