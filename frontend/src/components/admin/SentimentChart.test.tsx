import { render, screen } from "@testing-library/react"
import { vi, describe, it, expect } from "vitest"
import { SentimentChart } from "./SentimentChart"

// Mock recharts components
vi.mock("recharts", () => ({
  PieChart: ({ children }: any) => <div>{children}</div>,
  Pie: ({ children, data }: any) => (
    <div>
      {data?.map((entry: any, i: number) => (
        <div key={i} data-name={entry.name} data-value={entry.value}>
          {entry.name} {entry.value}%
        </div>
      ))}
      {children}
    </div>
  ),
  Cell: () => <div>Cell</div>,
  ResponsiveContainer: ({ children }: any) => <div>{children}</div>,
  BarChart: ({ children }: any) => <div>{children}</div>,
  Bar: () => <div>Bar</div>,
  XAxis: () => <div>XAxis</div>,
  YAxis: () => <div>YAxis</div>,
  Tooltip: () => <div>Tooltip</div>,
  CartesianGrid: () => <div>CartesianGrid</div>,
}))

describe("SentimentChart", () => {
  it("renders '暂无情感数据' when both data and trend are undefined", () => {
    render(<SentimentChart />)
    expect(screen.getByText("暂无情感数据")).toBeInTheDocument()
  })

  it("renders '情感分布' header when data is provided", () => {
    const pieData = [
      { name: "正面", value: 60, fill: "#22c55e" },
      { name: "中性", value: 30, fill: "#a1a1aa" },
      { name: "负面", value: 10, fill: "#ef4444" },
    ]
    render(<SentimentChart data={pieData} />)
    expect(screen.getByText("情感分布")).toBeInTheDocument()
  })

  it("renders '情感趋势' header when trend is provided", () => {
    const trendData = [
      { date: "2024-01", positive: 40, neutral: 30, negative: 30 },
      { date: "2024-02", positive: 50, neutral: 25, negative: 25 },
    ]
    render(<SentimentChart trend={trendData} />)
    expect(screen.getByText("情感趋势")).toBeInTheDocument()
  })

  it("renders both sections when both data and trend are provided", () => {
    const pieData = [
      { name: "正面", value: 60, fill: "#22c55e" },
      { name: "中性", value: 30, fill: "#a1a1aa" },
      { name: "负面", value: 10, fill: "#ef4444" },
    ]
    const trendData = [
      { date: "2024-01", positive: 40, neutral: 30, negative: 30 },
      { date: "2024-02", positive: 50, neutral: 25, negative: 25 },
    ]
    render(<SentimentChart data={pieData} trend={trendData} />)
    expect(screen.getByText("情感分布")).toBeInTheDocument()
    expect(screen.getByText("情感趋势")).toBeInTheDocument()
  })
})
