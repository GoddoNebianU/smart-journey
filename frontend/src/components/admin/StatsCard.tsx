import type { ReactNode } from "react"
import { Card } from "@/components/ui/card"

interface StatsCardProps {
  label: string
  value: string | number
  change?: string
  icon?: ReactNode
}

export function StatsCard({ label, value, change, icon }: StatsCardProps) {
  return (
    <Card className="p-6">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">{label}</p>
        {icon && <span className="text-2xl">{icon}</span>}
      </div>
      <p className="text-3xl font-bold mt-1">{value}</p>
      {change && (
        <p className={`text-sm mt-1 ${change.startsWith("+") ? "text-green-500" : "text-red-500"}`}>
          {change}
        </p>
      )}
    </Card>
  )
}
