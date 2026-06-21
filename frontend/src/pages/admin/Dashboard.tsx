import { useState, useEffect } from "react"
import { Card, Row, Col, Spin } from "antd"
import { StatsCard } from "@/components/admin/StatsCard"
import { SentimentChart } from "@/components/admin/SentimentChart"
import { KeywordCloud } from "@/components/admin/KeywordCloud"
import { api } from "@/lib/api"
import { handleApiError } from "@/lib/error"
import { useAdminStore } from "@/stores/admin"
import type { DashboardData, SentimentTrendItem, SentimentResponse } from "@/types"

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null)
  const [sentiment, setSentiment] = useState<SentimentTrendItem[]>([])
  const scenicAreaId = useAdminStore((s) => s.scenicAreaId)

  useEffect(() => {
    if (!scenicAreaId) return
    setData(null)
    setSentiment([])
    Promise.all([
      api.get<DashboardData>("/admin/dashboard"),
      api.get<SentimentResponse>("/admin/reports/sentiment").catch(() => null),
    ]).then(([dashboardData, sentimentData]) => {
      setData(dashboardData)
      setSentiment(sentimentData?.trend ?? [])
    }).catch((err) => handleApiError(err, "加载面板数据失败"))
  }, [scenicAreaId])

  if (!data) {
    return <Spin size="large" style={{ display: "flex", justifyContent: "center", marginTop: 80 }} />
  }

  const stats = [
    { label: "今日会话", value: data.today.sessions },
    { label: "在线访客", value: data.today.online_visitors },
    { label: "满意度", value: `${Math.round(data.today.satisfaction * 100)}%` },
    { label: "热词数", value: data.today.top_keywords.length },
  ]

  return (
    <div>
      <h1 style={{ fontSize: 24, fontWeight: 600, marginBottom: 24 }}>管理面板</h1>

      <Row gutter={[16, 16]}>
        {stats.map((stat) => (
          <Col span={6} key={stat.label}>
            <StatsCard label={stat.label} value={stat.value} />
          </Col>
        ))}
      </Row>

      <Row gutter={16} style={{ marginTop: 24 }}>
        <Col span={12}>
          <Card title="情感趋势">
            <SentimentChart trend={sentiment.length > 0 ? sentiment : undefined} />
          </Card>
        </Col>
        <Col span={12}>
          <Card title="热门话题">
            <KeywordCloud keywords={data.today.top_keywords} />
          </Card>
        </Col>
      </Row>
    </div>
  )
}
