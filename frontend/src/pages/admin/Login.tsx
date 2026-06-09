import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { useAdminStore } from "@/stores/admin"

export default function Login() {
  const [key, setKey] = useState("")
  const [error, setError] = useState("")
  const { login } = useAdminStore()
  const navigate = useNavigate()

  const handleLogin = async () => {
    try {
      const res = await fetch(`${import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api"}/admin/verify`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ api_key: key }),
      })
      if (res.ok) {
        login(key)
        navigate("/admin")
      } else {
        setError("密钥无效")
      }
    } catch {
      setError("连接失败")
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-background">
      <Card className="p-8 w-full max-w-sm space-y-6">
        <div className="text-center">
          <h1 className="text-2xl font-bold">管理后台登录</h1>
          <p className="text-sm text-muted-foreground mt-2">请输入管理密钥</p>
        </div>

        <input
          type="password"
          className="w-full rounded-md border px-3 py-2 text-sm"
          placeholder="API Key"
          value={key}
          onChange={(e) => { setKey(e.target.value); setError("") }}
          onKeyDown={(e) => e.key === "Enter" && handleLogin()}
        />

        {error && <p className="text-sm text-red-500 text-center">{error}</p>}

        <Button className="w-full" onClick={handleLogin}>
          验证登录
        </Button>
      </Card>
    </div>
  )
}
