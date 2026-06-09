import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts"

interface SentimentChartProps {
  data?: Array<{ name: string; value: number; fill: string }>
  trend?: Array<{ date: string; positive: number; neutral: number; negative: number }>
}

export function SentimentChart({ data, trend }: SentimentChartProps) {
  if (!data && !trend) {
    return <div style={{ textAlign: "center", padding: 40, color: "#999" }}>暂无情感数据</div>
  }

  return (
    <div className="space-y-6">
      {data && (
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
      )}
      {trend && (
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
      )}
    </div>
  )
}
