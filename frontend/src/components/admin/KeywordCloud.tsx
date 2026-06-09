import { Tag } from "antd"

interface KeywordCloudProps {
  keywords?: Array<{ word: string; count: number }>
}

export function KeywordCloud({ keywords }: KeywordCloudProps) {
  if (!keywords || keywords.length === 0) {
    return <div style={{ textAlign: "center", color: "#999", padding: 24 }}>暂无数据</div>
  }

  const maxCount = Math.max(...keywords.map((k) => k.count))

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
