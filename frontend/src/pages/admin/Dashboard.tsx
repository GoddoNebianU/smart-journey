import { useState, useEffect } from "react"
import { Card } from "@/components/ui/card"
import { StatsCard } from "@/components/admin/StatsCard"
import { SentimentChart } from "@/components/admin/SentimentChart"
import { KeywordCloud } from "@/components/admin/KeywordCloud"
import { api } from "@/lib/api"

interface DashboardData {
  today: {
    sessions: number
    online_visitors: number
    satisfaction: number
    top_keywords: Array<{ word: string; count: number }>
  }
  trend: Array<{ date: string; satisfaction: number; sessions: number }>
}

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null)

  useEffect(() => {
    api.get<DashboardData>("/admin/dashboard").then(setData).catch(() => {})
  }, [])

  const stats = [
    { label: "今日会话", value: data?.today.sessions ?? 0, change: "", icon: "💬" },
    { label: "在线访客", value: data?.today.online_visitors ?? 0, change: "", icon: "👥" },
    { label: "满意度", value: data ? `${Math.round(data.today.satisfaction * 100)}%` : "—", change: "", icon: "😊" },
    { label: "热词数", value: data?.today.top_keywords.length ?? 0, change: "", icon: "📊" },
  ]

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">管理面板</h1>

      <div className="grid grid-cols-4 gap-4">
        {stats.map((stat) => (
          <StatsCard key={stat.label} label={stat.label} value={stat.value} icon={stat.icon} />
        ))}
      </div>

      <div className="grid grid-cols-2 gap-6">
        <Card className="p-6">
          <h3 className="font-semibold mb-4">情感趋势</h3>
          <SentimentChart />
        </Card>
        <Card className="p-6">
          <h3 className="font-semibold mb-4">热门话题</h3>
          <KeywordCloud keywords={data?.today.top_keywords} />
        </Card>
      </div>
    </div>
  )
}
