import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts"

interface SentimentChartProps {
  data?: Array<{ name: string; value: number; fill: string }>
  trend?: Array<{ date: string; positive: number; neutral: number; negative: number }>
}

const DEFAULT_DATA = [
  { name: "正面", value: 85, fill: "#22c55e" },
  { name: "中性", value: 12, fill: "#a1a1aa" },
  { name: "负面", value: 3, fill: "#ef4444" },
]

const DEFAULT_TREND = [
  { date: "周一", positive: 78, neutral: 18, negative: 4 },
  { date: "周二", positive: 82, neutral: 14, negative: 4 },
  { date: "周三", positive: 85, neutral: 11, negative: 4 },
  { date: "周四", positive: 80, neutral: 16, negative: 4 },
  { date: "周五", positive: 88, neutral: 9, negative: 3 },
  { date: "周六", positive: 92, neutral: 6, negative: 2 },
  { date: "周日", positive: 90, neutral: 8, negative: 2 },
]

export function SentimentChart({ data = DEFAULT_DATA, trend = DEFAULT_TREND }: SentimentChartProps) {
  return (
    <div className="space-y-6">
      <div>
        <h4 className="text-sm font-medium mb-2">情感分布</h4>
        <ResponsiveContainer width="100%" height={200}>
          <PieChart>
            <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label={({ name, value }) => `${name} ${value}%`}>
              {data.map((entry, i) => (
                <Cell key={i} fill={entry.fill} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      </div>

      <div>
        <h4 className="text-sm font-medium mb-2">情感趋势</h4>
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={trend}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="positive" stackId="a" fill="#22c55e" />
            <Bar dataKey="neutral" stackId="a" fill="#a1a1aa" />
            <Bar dataKey="negative" stackId="a" fill="#ef4444" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
