import { useState, useEffect } from "react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { SentimentChart } from "@/components/admin/SentimentChart"
import { KeywordCloud } from "@/components/admin/KeywordCloud"
import { api } from "@/lib/api"

interface SentimentData {
  data: Array<{ date: string; positive: number; neutral: number; negative: number }>
}

interface KeywordData {
  keywords: Array<{ word: string; count: number }>
}

export default function Reports() {
  const [sentiment, setSentiment] = useState<SentimentData["data"]>([])
  const [keywords, setKeywords] = useState<KeywordData["keywords"]>([])
  const [generating, setGenerating] = useState(false)
  const [generateError, setGenerateError] = useState<string | null>(null)

  useEffect(() => {
    api.get<{trend: SentimentData["data"]}>("/admin/reports/sentiment").then((data) => setSentiment(data.trend || [])).catch(() => {})
    api.get<{keywords: KeywordData["keywords"]}>("/admin/reports/keywords").then((data) => setKeywords(data.keywords || [])).catch(() => {})
  }, [])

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
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">数据报告</h1>
        <div className="flex items-center gap-3">
          {generateError && <span className="text-sm text-destructive">{generateError}</span>}
          <Button onClick={handleGenerate} disabled={generating}>
            {generating ? "生成中..." : "生成报告"}
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-6">
        <Card className="p-6">
          <h3 className="font-semibold mb-4">情感分析</h3>
          <SentimentChart trend={sentiment.length > 0 ? sentiment : undefined} />
        </Card>

        <Card className="p-6">
          <h3 className="font-semibold mb-4">热门关键词</h3>
          <KeywordCloud keywords={keywords.length > 0 ? keywords : undefined} />
        </Card>
      </div>

      <Card className="p-6">
        <h3 className="font-semibold mb-4">AI 建议</h3>
        <p className="text-muted-foreground">
          报告生成功能将基于情感分析和关键词统计，自动生成运营建议。请点击"生成报告"获取最新分析。
        </p>
      </Card>
    </div>
  )
}
