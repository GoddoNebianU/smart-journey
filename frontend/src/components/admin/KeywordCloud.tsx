import { Tag } from "antd"

interface KeywordCloudProps {
  keywords?: Array<{ word: string; count: number }>
}

const DEFAULT_KEYWORDS = [
  { word: "大佛", count: 156 },
  { word: "梵宫", count: 132 },
  { word: "九龙灌浴", count: 98 },
  { word: "灵山", count: 89 },
  { word: "拈花湾", count: 76 },
  { word: "佛教", count: 65 },
  { word: "文化", count: 58 },
  { word: "表演", count: 45 },
  { word: "禅意", count: 38 },
  { word: "建筑", count: 32 },
  { word: "历史", count: 28 },
  { word: "祈福", count: 24 },
  { word: "素食", count: 18 },
  { word: "夜景", count: 15 },
  { word: "亲子", count: 12 },
]

export function KeywordCloud({ keywords = DEFAULT_KEYWORDS }: KeywordCloudProps) {
  if (keywords.length === 0) {
    return <div style={{ textAlign: "center", color: "#999", padding: 24 }}>暂无数据</div>
  }

  const maxCount = Math.max(...keywords.map((k) => k.count), 1)

  return (
    <div style={{ display: "flex", flexWrap: "wrap", gap: 8, justifyContent: "center" }}>
      {keywords.map(({ word, count }) => {
        const ratio = count / maxCount
        const color = ratio > 0.7 ? "red" : ratio > 0.4 ? "blue" : "default"
        return (
          <Tag key={word} color={color} title={`${word}: ${count}次`}>
            {word}
          </Tag>
        )
      })}
    </div>
  )
}
