import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"

export default function Settings() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">系统设置</h1>

      <Card className="p-6">
        <h3 className="font-semibold mb-4">数字人配置</h3>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <p className="text-sm text-muted-foreground">名称</p>
            <p>灵灵</p>
          </div>
          <div>
            <p className="text-sm text-muted-foreground">语音</p>
            <p>bella</p>
          </div>
          <div>
            <p className="text-sm text-muted-foreground">语速</p>
            <p>1.0x</p>
          </div>
          <div>
            <p className="text-sm text-muted-foreground">状态</p>
            <p className="text-green-500">已激活</p>
          </div>
        </div>
        <div className="mt-4 flex gap-2">
          <Button variant="outline">修改配置</Button>
          <Button variant="outline">上传形象图片</Button>
        </div>
      </Card>

      <Card className="p-6">
        <h3 className="font-semibold mb-4">API 密钥</h3>
        <p className="text-sm text-muted-foreground">管理后台访问密钥，用于鉴权管理端接口。</p>
        <div className="mt-2 flex gap-2">
          <code className="px-3 py-1 bg-muted rounded text-sm">••••••••</code>
          <Button variant="outline" size="sm">重置</Button>
        </div>
      </Card>
    </div>
  )
}
