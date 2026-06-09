import { render, screen, fireEvent } from "@testing-library/react"
import { DataTable } from "./DataTable"

interface TestRow {
  name: string
  age: number
  id: string
}

const columns = [
  { key: "name" as const, header: "姓名" },
  { key: "age" as const, header: "年龄" },
]

const data: TestRow[] = [
  { name: "张三", age: 25, id: "1" },
  { name: "李四", age: 30, id: "2" },
]

describe("DataTable", () => {
  it("renders column headers", () => {
    render(<DataTable columns={columns} data={data} />)
    expect(screen.getByText("姓名")).toBeInTheDocument()
    expect(screen.getByText("年龄")).toBeInTheDocument()
  })

  it("renders data rows", () => {
    render(<DataTable columns={columns} data={data} />)
    expect(screen.getByText("张三")).toBeInTheDocument()
    expect(screen.getByText("李四")).toBeInTheDocument()
    expect(screen.getByText("25")).toBeInTheDocument()
    expect(screen.getByText("30")).toBeInTheDocument()
  })

  it("shows empty text when no data", () => {
    render(<DataTable columns={columns} data={[]} />)
    expect(screen.getByText("暂无数据")).toBeInTheDocument()
  })

  it("renders edit button and triggers onEdit", () => {
    const onEdit = vi.fn()
    render(<DataTable columns={columns} data={data} onEdit={onEdit} />)
    const editButtons = screen.getAllByText("编辑")
    expect(editButtons).toHaveLength(2)
    fireEvent.click(editButtons[0])
    expect(onEdit).toHaveBeenCalledWith(data[0])
  })

  it("renders delete button and triggers onDelete", () => {
    const onDelete = vi.fn()
    render(<DataTable columns={columns} data={data} onDelete={onDelete} />)
    const deleteButtons = screen.getAllByText("删除")
    expect(deleteButtons).toHaveLength(2)
    fireEvent.click(deleteButtons[0])
    expect(onDelete).toHaveBeenCalledWith(data[0])
  })
})
