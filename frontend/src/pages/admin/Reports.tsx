import { useState, useEffect } from "react"
import { Card, Button, Row, Col, Typography, Alert, Space, Spin } from "antd"
import { SentimentChart } from "@/components/admin/SentimentChart"
import { KeywordCloud } from "@/components/admin/KeywordCloud"
import { api } from "@/lib/api"
import { useAdminStore } from "@/stores/admin"

export default function Reports() {
  const [sentiment, setSentiment] = useState<Array<{ date: string; positive: number; neutral: number; negative: number }>>([])
  const [keywords, setKeywords] = useState<Array<{ word: string; count: number }>>([])
  const [loading, setLoading] = useState(false)
  const [generating, setGenerating] = useState(false)
  const [generateError, setGenerateError] = useState<string | null>(null)
  const scenicAreaId = useAdminStore((s) => s.scenicAreaId)

  useEffect(() => {
    if (!scenicAreaId) return
    setLoading(true)
    setSentiment([])
    setKeywords([])
    Promise.all([
      api.get<{ trend: Array<{ date: string; positive: number; neutral: number; negative: number }> }>("/admin/reports/sentiment"),
      api.get<{ keywords: Array<{ word: string; count: number }> }>("/admin/reports/keywords"),
    ]).then(([sentimentData, keywordsData]) => {
      setSentiment(sentimentData.trend || [])
      setKeywords(keywordsData.keywords || [])
    }).catch(() => {}).finally(() => setLoading(false))
  }, [scenicAreaId])

  const handleGenerate = async () => {
    setGenerating(true)
    setGenerateError(null)
    try {
      await api.post("/admin/reports/generate", {
        start_date: new Date(Date.now() - 7 * 86400000).toISOString().slice(0, 10),
        end_date: new Date().toISOString().slice(0, 10),
      })
    } catch {
      setGenerateError("报告生成功能暂未开放，敬请期待")
    } finally {
      setGenerating(false)
    }
  }

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24 }}>
        <Typography.Title level={3} style={{ margin: 0 }}>数据报告</Typography.Title>
        <Space>
          {generateError && (
            <Alert description={generateError} type="warning" showIcon closable />
          )}
          <Button type="primary" onClick={handleGenerate} loading={generating}>
            生成报告
          </Button>
        </Space>
      </div>

      <Spin spinning={loading}>
        <Row gutter={16}>
          <Col span={12}>
            <Card title="情感分析">
              <SentimentChart trend={sentiment.length > 0 ? sentiment : undefined} />
            </Card>
          </Col>
          <Col span={12}>
            <Card title="热门关键词">
              <KeywordCloud keywords={keywords.length > 0 ? keywords : undefined} />
            </Card>
          </Col>
        </Row>

        <Card title="AI 建议" style={{ marginTop: 16 }}>
          <Typography.Text type="secondary">
            报告生成功能将基于情感分析和关键词统计，自动生成运营建议。请点击"生成报告"获取最新分析。
          </Typography.Text>
        </Card>
      </Spin>
    </div>
  )
}
