import type { ReactNode } from "react"
import { Table, Button, Space } from "antd"
import type { ColumnsType } from "antd/es/table"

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
  const antColumns: ColumnsType<T> = columns.map((col) => ({
    title: col.header,
    dataIndex: col.key as string,
    key: String(col.key),
    render: col.render ? (_: unknown, record: T) => col.render!(record) : undefined,
  }))

  if (onEdit || onDelete) {
    antColumns.push({
      title: "操作",
      key: "action",
      render: (_: unknown, record: T) => (
        <Space>
          {onEdit && <Button type="link" size="small" onClick={() => onEdit(record)}>编辑</Button>}
          {onDelete && <Button type="link" size="small" danger onClick={() => onDelete(record)}>删除</Button>}
        </Space>
      ),
    })
  }

  return (
    <Table
      columns={antColumns}
      dataSource={data}
      rowKey={(_, index) => String(index ?? 0)}
      pagination={false}
      locale={{ emptyText: "暂无数据" }}
    />
  )
}
