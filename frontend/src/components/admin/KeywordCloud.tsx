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
  const maxCount = Math.max(...keywords.map((k) => k.count))

  return (
    <div className="flex flex-wrap gap-2 items-center justify-center">
      {keywords.map(({ word, count }) => {
        const ratio = count / maxCount
        const size = ratio > 0.7 ? "text-xl font-bold" : ratio > 0.4 ? "text-base font-semibold" : "text-sm"
        const opacity = Math.max(0.4, ratio)
        return (
          <span
            key={word}
            className={`px-2 py-1 bg-muted rounded ${size}`}
            style={{ opacity }}
            title={`${word}: ${count}次`}
          >
            {word}
          </span>
        )
      })}
    </div>
  )
}
