import { Card } from "@/components/ui/card"

const STATS = [
  { label: "今日会话", value: 128, change: "+12%" },
  { label: "今日消息", value: 856, change: "+8%" },
  { label: "平均满意度", value: "92%", change: "+3%" },
  { label: "活跃用户", value: 64, change: "+5%" },
]

export default function Dashboard() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">管理面板</h1>

      <div className="grid grid-cols-4 gap-4">
        {STATS.map((stat) => (
          <Card key={stat.label} className="p-6">
            <p className="text-sm text-muted-foreground">{stat.label}</p>
            <p className="text-3xl font-bold mt-1">{stat.value}</p>
            <p className="text-sm text-green-500 mt-1">{stat.change}</p>
          </Card>
        ))}
      </div>

      <div className="grid grid-cols-2 gap-6">
        <Card className="p-6">
          <h3 className="font-semibold mb-4">情感趋势</h3>
          <div className="h-64 flex items-center justify-center text-muted-foreground">
            情感分析图表（Recharts）
          </div>
        </Card>
        <Card className="p-6">
          <h3 className="font-semibold mb-4">热门话题</h3>
          <div className="h-64 flex items-center justify-center text-muted-foreground">
            关键词统计
          </div>
        </Card>
      </div>
    </div>
  )
}
