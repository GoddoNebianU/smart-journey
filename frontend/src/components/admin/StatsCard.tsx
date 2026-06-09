import type { ReactNode } from "react"
import { Card, Statistic } from "antd"

interface StatsCardProps {
  label: string
  value: string | number
  icon?: ReactNode
}

export function StatsCard({ label, value, icon }: StatsCardProps) {
  return (
    <Card>
      <Statistic title={label} value={value} prefix={icon} />
    </Card>
  )
}
