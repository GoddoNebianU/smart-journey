import type { ReactNode } from "react"
import { Button } from "@/components/ui/button"

interface Column<T> {
  key: keyof T | string
  header: string
  render?: (row: T) => ReactNode
}

interface DataTableProps<T> {
  columns: Column<T>[]
  data: T[]
  onEdit?: (row: T) => void
  onDelete?: (row: T) => void
}

export function DataTable<T extends Record<string, unknown>>({ columns, data, onEdit, onDelete }: DataTableProps<T>) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b">
            {columns.map((col) => (
              <th key={String(col.key)} className="text-left p-3 font-medium text-muted-foreground">
                {col.header}
              </th>
            ))}
            {(onEdit || onDelete) && <th className="text-left p-3 font-medium text-muted-foreground">操作</th>}
          </tr>
        </thead>
        <tbody>
          {data.map((row, i) => (
            <tr key={i} className="border-b hover:bg-muted/50">
              {columns.map((col) => (
                <td key={String(col.key)} className="p-3">
                  {col.render ? col.render(row) : String(row[col.key] ?? "")}
                </td>
              ))}
              {(onEdit || onDelete) && (
                <td className="p-3">
                  <div className="flex gap-2">
                    {onEdit && <Button variant="ghost" size="sm" onClick={() => onEdit(row)}>编辑</Button>}
                    {onDelete && <Button variant="ghost" size="sm" onClick={() => onDelete(row)}>删除</Button>}
                  </div>
                </td>
              )}
            </tr>
          ))}
          {data.length === 0 && (
            <tr>
              <td colSpan={columns.length + (onEdit || onDelete ? 1 : 0)} className="p-8 text-center text-muted-foreground">
                暂无数据
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  )
}
