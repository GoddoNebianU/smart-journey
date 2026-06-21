import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { Card, Button, Input, Alert, Typography } from "antd"
import { KeyOutlined } from "@ant-design/icons"
import { useAdminStore } from "@/stores/admin"
import { api } from "@/lib/api"

export default function Login() {
  const [key, setKey] = useState("")
  const [error, setError] = useState("")
  const login = useAdminStore((s) => s.login)
  const navigate = useNavigate()

  const handleLogin = async () => {
    try {
      await api.post("/admin/verify", { api_key: key })
      login(key)
      navigate("/admin")
    } catch {
      setError("密钥无效或连接失败")
    }
  }

  return (
    <div style={{ minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", background: "#f5f5f5" }}>
      <Card style={{ width: 400 }}>
        <div style={{ textAlign: "center", marginBottom: 24 }}>
          <Typography.Title level={3} style={{ margin: 0 }}>管理后台登录</Typography.Title>
          <Typography.Text type="secondary" style={{ marginTop: 8, display: "block" }}>请输入管理密钥</Typography.Text>
        </div>

        <Input.Password
          placeholder="API Key"
          value={key}
          onChange={(e) => { setKey(e.target.value); setError("") }}
          onKeyDown={(e) => e.key === "Enter" && handleLogin()}
          prefix={<KeyOutlined />}
          style={{ marginBottom: 16 }}
        />

        {error && <Alert description={error} type="error" showIcon style={{ marginBottom: 16 }} />}

        <Button type="primary" block onClick={handleLogin}>
          验证登录
        </Button>
      </Card>
    </div>
  )
}
